#include "types.h"
#include "riscv.h"
#include "memlayout.h"
#include "course_sid.h"
#include "proc.h"
#include "spinlock.h"

extern char trampoline[];
extern char uservec[];
extern char userret[];
extern char kernelvec[];
extern pagetable_t kernel_pagetable;

void syscall(void);
uint64 usertrap(void);
void uartintr(void);
void virtio_disk_intr(void);
int plic_claim(void);
void plic_complete(int);
void printf(const char *, ...);
int cow_alloc(pagetable_t, uint64);

static uint ticks;
static struct spinlock tickslock;

void
trapinit(void)
{
  initlock(&tickslock, "ticks");
}

uint
ticks_read(void)
{
  acquire(&tickslock);
  uint value = ticks;
  release(&tickslock);
  return value;
}

int
pause_ticks(int n)
{
  /* 负数 tick 没有合法含义。 */
  if (n < 0)
    return -1;

  /* ticks 的读取以及“检查后入睡”的原子性都由 tickslock 保护。 */
  acquire(&tickslock);

  /* 记录调用 pause 时的全局 tick，后面用无符号差值判断经过时间。 */
  uint start = ticks;

  while (ticks - start < (uint)n) {
    /* 被 kill 的进程停止继续等待，让 usertrap 尽快处理退出。 */
    if (myproc()->killed) {
      release(&tickslock);
      return -1;
    }

    /*
     * 时间未到就睡在 &ticks 频道。
     * sleep 先取得 p->lock 再释放 tickslock，避免错过 clockintr 的 wakeup。
     */
    sleep(&ticks, &tickslock);
  }

  /* 已经过了至少 n 个 tick，恢复调用者不持 tickslock 的状态。 */
  release(&tickslock);
  return 0;
}

static void
clockintr(void)
{
  /* 全局 tick 及对应的睡眠条件由 tickslock 保护。 */
  acquire(&tickslock);

  /* 每次 supervisor timer interrupt 代表经过一个实验 tick。 */
  ticks++;

  /* pause_ticks 的等待者都睡在 &ticks 这个频道，tick 变化后让它们重查。 */
  wakeup(&ticks);

  release(&tickslock);

  /* 把下一次时钟中断安排在当前 time CSR 的 200000 个计数之后。 */
  w_stimecmp(r_time() + (uint64)LAB2_TICK * 100000);
}

static int
devintr(void)
{
  uint64 cause = r_scause();
  if (cause == 0x8000000000000009L) {
    /* 第1段·站6入口：外部中断经 PLIC 确认是否来自 UART 键盘。 */
    int irq = plic_claim();
    if (irq == UART0_IRQ) uartintr();
    else if (irq == VIRTIO0_IRQ) virtio_disk_intr();
    if (irq) plic_complete(irq);
    return 1;
  }
  if (cause == 0x8000000000000005L) {
    clockintr();
    return 2;
  }
  return 0;
}

static void
prepare_return(void)
{
  struct proc *p = myproc();
  intr_off();
  uint64 trampoline_uservec = TRAMPOLINE + (uservec - trampoline);
  w_stvec(trampoline_uservec);
  p->trapframe->kernel_satp = MAKE_SATP(kernel_pagetable);
  p->trapframe->kernel_sp = p->kstack + PGSIZE;
  p->trapframe->kernel_trap = (uint64)usertrap;
  p->trapframe->kernel_hartid = r_tp();
  uint64 status = r_sstatus();
  status &= ~SSTATUS_SPP;
  status |= SSTATUS_SPIE;
  w_sstatus(status);
  w_sepc(p->trapframe->epc);
}

uint64
usertrap(void)
{
  /*
   * 第1段·站2：Shell 的 read 桩执行 ecall 后进入这里。
   * scause=8 表示 U 态 ecall；保存断点、跳过 ecall，再进入 syscall 分发。
   */
  /* 现在已经在内核页表上，后续内核态 trap 应进入 kernelvec。 */
  w_stvec((uint64)kernelvec);

  /* uservec 已把用户寄存器保存进当前进程的 trapframe。 */
  struct proc *p = myproc();

  /* sepc 是产生 trap 的用户指令地址，保存后才能最终回到原执行点。 */
  p->trapframe->epc = r_sepc();

  /* scause 区分系统调用、设备中断、时钟中断和非法异常。 */
  uint64 cause = r_scause();

  if (cause == 8) {
    /* ecall 返回后应执行下一条用户指令，不能再次执行同一个 ecall。 */
    p->trapframe->epc += 4;

    /* 系统调用可能睡眠或等待设备，进入分发前允许中断。 */
    intr_on();

    /* 第1段·站3入口：a7 选择 SYS_read，a0-a2 是 fd、缓冲区和长度。 */
    syscall();
  } else if (cause == 15) {
#if LAB5_KILL_SEMANTICS == 0
    if (p->killed)
      proc_exit(-1);
#endif
    if (cow_alloc(p->pagetable, r_stval()) < 0) {
      printf("user trap pid=%d scause=%lx sepc=%lx stval=%lx\n",
             p->pid, cause, r_sepc(), r_stval());
#if LAB5_KILL_SEMANTICS == 0
      proc_exit(-1);
#else
      p->killed = 1;
#endif
    }
  } else {
    /* 设备中断返回 1，时钟中断返回 2，无法识别返回 0。 */
    int which = devintr();

    /* 不是已知中断，说明用户程序触发了非法访问等异常。 */
    if (which == 0) {
      printf("user trap pid=%d scause=%lx sepc=%lx stval=%lx\n",
             p->pid, cause, r_sepc(), r_stval());
      proc_exit(-1);
    }

    if (which == 2) {
      /* 只统计从用户态进入的时钟中断，作为累计 CPU tick。 */
      p->cpu_ticks++;

      /* 记录当前连续时间片已经运行的 tick 数。 */
      p->last_slice_ticks++;

      /* 时钟到点后把进程改回 RUNNABLE，并切回 scheduler 重新选择。 */
      yield();
    }
  }

  /* kill 只设置标志；目标进程在这个安全点把自己正常转成 ZOMBIE。 */
  if (p->killed)
    proc_exit(-1);

  /* 设置 stvec、sstatus、sepc 和 trapframe 中的内核返回信息。 */
  prepare_return();

  /* userret 用该 satp 切回当前进程用户页表，然后恢复寄存器并 sret。 */
  return MAKE_SATP(myproc()->pagetable);
}

void
kerneltrap(void)
{
  /* 切换或中断处理可能改写 CSR，先保存被打断内核流的返回现场。 */
  uint64 sepc = r_sepc();
  uint64 status = r_sstatus();

  /* 内核态这里只处理 UART 和时钟；当前实现不在 kerneltrap 中 yield。 */
  if (devintr() == 0) {
    printf("kernel trap scause=%lx sepc=%lx stval=%lx\n",
           r_scause(), sepc, r_stval());
    for (;;) asm volatile("wfi");
  }

  /* 恢复原 sepc/sstatus，使 kernelvec 的 sret 回到被中断的内核指令。 */
  w_sepc(sepc);
  w_sstatus(status);
}

/*
 * user_enter()：从内核态进入用户态。
 *
 * 主要流程：
 * 1. 设置返回用户态所需的 sstatus 和 sepc
 * 2. 计算 userret 在 Trampoline 中的虚拟地址
 * 3. 生成当前进程用户页表对应的 satp 值
 * 4. 跳转到 userret，完成页表切换和寄存器恢复
 * 5. 最终由 userret 中的 sret 进入用户态
 */
void __attribute__((noreturn))
user_enter(void)
{
  /*
   * 1. 准备返回用户态的 CPU 状态。
   *
   * prepare_return() 通常负责：
   *
   * - 设置 sstatus.SPP = 0
   *   使 sret 返回 User Mode。
   *
   * - 设置 sstatus.SPIE
   *   为返回后的中断状态做好准备。
   *
   * - 设置 sepc = 当前进程的 trapframe->epc
   *   指定用户程序恢复执行的地址。
   *
   * - 设置 stvec 指向 Trampoline 的 uservec，
   *   使下一次用户态 Trap 能够正确进入内核。
   *
   */
  prepare_return();

  /*
   * 2. 计算 userret 在 Trampoline 中的虚拟地址。
   *
   * TRAMPOLINE：
   *   Trampoline 在页表中的固定虚拟地址。
   *
   * userret - trampoline：
   *   userret 相对于 Trampoline 起始位置的偏移。
   *
   * 两者相加，得到 userret 的目标虚拟地址。
   */
  uint64 trampoline_userret =
      TRAMPOLINE + (userret - trampoline);

  /*
   * 3. 将计算得到的地址转换为函数指针并调用。
   *
   * myproc()->pagetable：
   *   当前进程的用户根页表。
   *
   * MAKE_SATP(...)：
   *   生成 Sv39 模式下的 satp 寄存器值。
   *
   * (void (*)(uint64))：
   *   将 trampoline_userret 转换为函数指针。
   *   该函数接收一个 uint64 参数，无返回值。
   *
   * 调用后，satp 值会按照 RISC-V 调用约定
   * 通过 a0 寄存器传递给 userret。
   *
   * userret 随后：
   *   ① 切换到用户页表
   *   ② 恢复 Trapframe 中的用户寄存器
   *   ③ 执行 sret 返回用户态
   */
  ((void (*)(uint64))trampoline_userret)(
      MAKE_SATP(myproc()->pagetable)
  );

  /*
   * 4. 告诉编译器：程序不应该执行到这里。
   *
   * 因为 userret 最终通过 sret 进入用户态，
   * 不会像普通 C 函数一样返回。
   */
  __builtin_unreachable();
}
