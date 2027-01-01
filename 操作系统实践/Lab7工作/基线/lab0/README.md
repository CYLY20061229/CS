# Lab0 阅读与剖析：`echo hi` 的生命周期

图中选择**单核、开机后第一条普通前台命令、控制台没有重定向**这一条具体执行路径。
## 1. 全系统控制流图

查看 [控制流 SVG](01-echo-控制流.svg) 或 [可编辑 DOT](01-echo-控制流.dot)。每个节点中的 `U/S`、栈与锁是**该节点的关键时刻**，不是声称整个函数一直不持锁。M 态只属于启动阶段，本图追踪的命令执行与通常的 S 态时钟/设备中断不进入 M 态。

1. `init` 的 `main()` 打开 `/console` 并 `dup(0)` 两次，所以其 `0/1/2` 最初都指向同一个控制台 `struct file`；`init` 再 `fork`、`exec("sh")`。Shell 的 `getcmd()` 先用 `write(2,"$ ",2)` 输出提示符，再由 `gets()` 反复调用 `read(0,&c,1)`。
2. 每个 `read` 从 `user/usys.pl` 生成的桩函数将系统调用号放入 `a7`、执行 `ecall`。CPU 从 U 态进 S 态，先在 `trampoline.S:uservec` 保存用户寄存器到 trapframe，再切到该进程内核栈和内核页表；`usertrap → syscall → sys_read → fileread → consoleread`。
3. 尚无整行输入时，`consoleread` 在 `cons.lock` 保护下检查缓冲区，调用 `sleep_prepare(&cons.r)`，**释放 `cons.lock` 后**才 `sleep()`。`sleep` 设置 `SLEEPING`，持该进程的 `p->lock` 经 `sched/swtch` 交给调度器；调度器用自己的栈运行。
4. 键盘字符触发 UART 外部中断：`kernelvec/kerneltrap → devintr → plic_claim → uartintr → consoleintr`。`consoleintr` 持 `cons.lock` 处理输入，`consputc/uartputc_sync` 会把键入字符回显到终端；这是输入回显，**不是 echo 程序的 `write` 输出**。回车使 `cons.w=cons.e` 并 `wakeup(&cons.r)`。调度器重新运行 Shell，`read` 取到行数据。
5. `sh.c:main` 对普通命令调用 `fork1()`；父 Shell 调用 `wait(0)`，必要时在以自身为等待通道的 `sleep_prepare(p) → sleep()` 中等待。子进程执行 `runcmd(parsecmd("echo hi"))`，`EXEC` 分支调用 `exec("echo", ["echo","hi",0])`。内核 `kfork` 拷贝用户内存与 trapframe、把子进程 `a0` 置零、`filedup` 继承文件引用；父进程得到子 PID。
6. `sys_exec → kexec` 从 ELF 构建新页表、装载代码与数据、建立 guard page 和用户栈；成功后以新页表替换旧页表，设置新 `epc` 与 `sp`。系统调用最终仍返回到用户态，但执行的是新镜像的 `start → echo.main`，**不会回到 Shell 中 `exec` 后面的失败提示语句**。
7. `echo.main` 对参数 `hi` 执行 `write(1,"hi",2)`，随后**另一次** `write(1,"\n",1)`。每次沿 `ecall → usertrap → syscall → sys_write → filewrite(FD_DEVICE) → devsw[CONSOLE].write → consolewrite → uartwrite`。`uartwrite` 持 `tx_lock`（**睡眠锁，不是自旋锁**），待 UART `LSR_TX_IDLE` 后写 `THR`，忙时可睡眠，发送完成由 UART 中断唤醒。屏幕出现 `hi` 和换行。
8. `echo` 调用 `exit(0)`；`kexit` 对每个打开的描述符执行 `fileclose`，通过引用计数避免泄漏，把自己标为 `ZOMBIE` 并唤醒 Shell。Shell 的 `wait` 回收子进程，回到下一轮提示符。

关键源码：`user/sh.c:134-196`、`user/ulib.c:69-85`、`user/usys.pl:9-22`、`kernel/trampoline.S:21-98`、`kernel/trap.c:38-95,188-220`、`kernel/syscall.c:137-150`、`kernel/sysfile.c:68-95,440-474`、`kernel/file.c:104-179`、`kernel/console.c:63-203`、`kernel/uart.c:76-155`、`kernel/proc.c:256-305,326-419,429-595`、`kernel/exec.c:27-149`。

## 2. `exec` 完成、echo 尚未执行首条用户指令时的快照

- [进程表 SVG](02a-进程表.svg)：选取 Shell 已进入 `wait` 且实际睡眠、调度器已选中 echo，echo 正从 `exec` 系统调用返回的**一个可能截面**。单核下 echo 为 `RUNNING`（S 态），Shell 与 init 为 `SLEEPING`；不同调度时序下它们的瞬时 `state` 可不同。`init → shell → echo` 是父子关系，`echo` 的 `pagetable` 已被新镜像替换。本地已构建 ELF 与 `USERSTACK=1` 下，`init.sz=0x4000`、首条命令时 `shell.sz=0x5000`、`echo.sz=0x4000`；这些不是对其他构建版本或运行历史的固定值。PID 通常是 1/2/3，但图用符号而不把 PID 当不变式。
- [页表 SVG](02b-页表.svg)：本地 `_echo` 的 ELF 可装载段为 `0x0–0x1000` (`R/X/U`) 与 `0x1000–0x2000` (`R/W/U`)；`0x2000–0x3000` 是分配了物理页但清除 `PTE_U` 的 guard page，**不是完全没有 PTE**；`0x3000–0x4000` 是 `R/W/U` 用户栈。此刻堆没有单独已分配页，未来增长从 `0x4000` 起。高地址 `TRAPFRAME=0x3fffffe000` 为 `R/W` 且不带 `U`，`TRAMPOLINE=0x3ffffff000` 为 `R/X` 且不带 `U`；二者是地址空间的顶部特殊映射，不计入低地址 `sz`。图中 `V` 表示有效位；物理页号与低地址页表页由运行时分配，不能静态写死。
- [文件表 SVG](02c-文件表.svg)：`init` 首次 `open("console")` 后两次 `dup(0)`，使 `0/1/2` 共享同一个 `struct file F`。Shell 与 echo 经两次 `fork` 的 `filedup` 增加引用，`exec` 不改 `ofile[]`。在这三个进程、没有其他引用的选定截面中，`F.ref=9`；这只是该执行路径上的计算值，不是固定常量。`F.type=FD_DEVICE`，`F.major=CONSOLE(1)`，`F.ip` 指向 `/console` 的设备 inode；写入按 `devsw[1].write=consolewrite` 分发，而不是把 `hi` 写入磁盘文件内容。

页表索引根据 `MAXVA=1<<38`、4 KiB 页计算：低地址映射走 `L2[0] → L1[0] → L0[0..3]`；`TRAPFRAME/TRAMPOLINE` 走 `L2[255] → L1[511] → L0[510/511]`。参考：`kernel/memlayout.h:46-63`、`kernel/riscv.h:389-417`、`kernel/proc.c:173-205,256-305`、`kernel/exec.c:59-140`、`kernel/vm.c:215-241,329-339`、`kernel/file.h:1-40`、`user/init.c:14-52`。ELF 段值取自本地 `riscv64-elf-readelf -l user/_echo`，不是对所有构建版本的承诺。

## 3. 一次时钟中断的微观旅程

查看 [中断 SVG](03-时钟中断.svg) 或 [可编辑 DOT](03-时钟中断.dot)。图选择正在 U 态运行的进程 `P`，`scause=0x8000000000000005`（S 态时钟中断）。硬件记录 `sepc/sstatus/scause`、转 S 态并按 `stvec` 跳 `uservec`；`uservec` 把通用寄存器存入 `P.trapframe`，加载 `P.kstack` 与内核页表后调用 `usertrap`。`usertrap` 保存 `sepc` 为 `trapframe.epc`，将 `stvec` 切到 `kernelvec`，`devintr → clockintr` 在 hart 0 短暂持 `tickslock` 更新 `ticks` 和唤醒等待者，再设置下一次 `stimecmp`。

`which_dev==2` 后 `yield` 获取 `P.lock`、设 `RUNNABLE`，`sched/swtch` 仅持 `P.lock` 从**P 的内核栈**切至**调度器栈**。调度器接过锁、释放，再选择某个 `RUNNABLE` 进程 `Q`；`Q` 可能等于 `P`，不能画成一定立刻返回原进程。`P` 将来再次被选中时才从 `swtch` 后继续，`yield` 释放 `P.lock`，`prepare_return` 关闭中断、设置 `stvec=uservec`、配置 trapframe 的 `kernel_*`、`sstatus.SPP=0`、`SPIE=1` 与 `sepc`。`userret` 切回用户页表、恢复通用寄存器，`sret` 返回 `P` 中断前的用户指令地址。时钟中断**不**像 `ecall` 一样将 `epc` 加 4。

关键源码：`kernel/trampoline.S:21-98,100-153`、`kernel/trap.c:38-132,166-220`、`kernel/proc.c:421-508`、`kernel/swtch.S:8-40`。



## 可复核命令

```bash
cd ../xv6-riscv
riscv64-elf-readelf -l user/_echo
make qemu CPUS=1
# 在 xv6 提示符输入 echo hi；退出 QEMU：Ctrl-a 后按 x
