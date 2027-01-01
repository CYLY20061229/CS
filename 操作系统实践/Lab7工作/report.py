from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as pm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor as color
pm.registerFont(TTFont('C','/Library/Fonts/Arial Unicode.ttf'))
c=Canvas('期末综合实验报告-第一至第四部分.pdf',pagesize=(595,842))
navy='#142F46';teal='#006E70';grey='#486171'
def txt(x,y,t,s=12,col=navy,f='C'):
 c.setFillColor(color(col));c.setFont(f,s);c.drawString(x,y,t)
def box(x,y,w,h,k):
 c.setFillColor(color(k));c.rect(x,y,w,h,fill=1,stroke=0)
def page(part,title,sub):
 global y
 n=c.getPageNumber()
 box(46,784,23,5,teal);txt(79,781,'操作系统实践 A    /    期末综合实验报告',10)
 txt(415,781,'RISC-V     /     2024302111036',10,grey)
 txt(46,734,part+'   '+title,23);txt(47,705,sub,11,teal)
 box(46,54,503,1,'#B8CDCF');txt(46,33,'内核版本    5c93ce6      /      lab1-6-final',9,grey);txt(517,32,'%02d'%n,12,teal)
 y=674
def end():
 print(c.getPageNumber(),y);assert y>50;c.showPage()
def h(t):
 global y
 y-=20;txt(46,y,t,15,teal);y-=28
def p(t):
 global y
 import re
 a=''
 for b in re.findall('[a-zA-Z0-9_./+=-]+|.',t):
  if pm.stringWidth(a+b,'C',12)>490 and b not in '，。；、）':
   txt(48,y,a);a=''
   y-=21
  a+=b
 txt(48,y,a);y-=32
def log(t):
 global y
 lines=t.split('|');z=18*len(lines)+20;box(46,y-z+10,503,z,navy)
 for a in lines:
  y-=12;txt(59,y,a,10,'#E4F8F6','Courier');y-=6
 y-=28
def row(a,b):
 global y
 box(46,y-27,503,44,'#EBF4F4');box(46,y-27,3,44,teal)
 txt(59,y-10,a,12,teal);txt(195,y-10,b,11);y-=51
page('一','从上电到第一个用户进程','全栈架构图    /    从上到下表示启动顺序，右栏说明每一步交给下一层的状态')
for a,b in [('01   引导   ·   Lab1','entry.S  →  start.c      装入启动栈，设置特权级，mret'),('02   内存   ·   Lab3','kinit  →  kvminit  →  kvminithart      建立 Sv39 内核映射'),('03   陷入   ·   Lab2','trapinit  →  UART / PLIC      接收时钟与设备中断'),('04   设备   ·   Lab6','binit  →  iinit  →  fileinit  →  virtio_disk_init'),('05   调度   ·   Lab4','userinit  →  scheduler  →  swtch  →  forkret'),('06   装载   ·   Lab6','fsinit  →  恢复日志  →  打开控制台  →  proc_exec("/sh")'),('07   用户态   ·   Lab5','sh  →  fork 共享页  →  exec 换页表  →  hi  →  exit')]:row(a,b)
h('为什么磁盘初始化分成两步')
p('main.c 先准备缓存、文件表和 VirtIO 队列。此时还没有可以睡眠的当前进程。若立即读超级块，磁盘等待就缺少可供调度器切出的上下文。')
p('在 kernel/proc.c 第 432–466 行，首进程进入 forkret 后先释放进程锁，再开中断并执行 fsinit。恢复完成后才查找根目录、分配标准描述符并装载 /sh。')
log('sh> hi|hi: user program running, pid=2')
end()
page('一','一次命令怎样跨过用户态边界','控制流与数据流    /    以 sh 执行 hi 为例')
h('输入与唤醒')
p('UART 收到字符后，控制台把它写进环形缓冲区。编辑位置允许撤销尚未提交的字符。换行使整行对读者可见。Shell 的 gets 读完一行后切分参数，再由子进程调用 exec。')
row('调用方向','用户桩 ecall  →  trampoline  →  usertrap  →  syscall')
row('返回方向','结果写入 a0  →  恢复用户页表和寄存器  →  sret')
h('两种返回地址')
p('kernel/trap.c 第 145–168 行按 scause 分流。用户态 ecall 的原因码为 8，保存的 epc 指向调用指令，分发前加 4。写缺页的原因码为 15，处理成功后要重试原写指令，提前推进 epc 会丢掉这次写入。')
p('fork 后，父子对原可写页都只有读权限。只有带 PTE_COW 标记的只读用户页才允许分离。真正的只读代码页即使触发同一种异常，也不能因此获得写权限。')
h('装载成功才替换旧地址空间')
p('proc.c 第 370–415 行先在临时页表中留出保护页，构建栈并将栈指针对齐到 16 字节。参数指针数组写入成功后才替换旧表。失败分支回收临时映射，避免留下半个新进程。')
log('CROSSPAGE PASS: n=100 status=7|T5-3 PASS: argc=2 argv[0]=echo aligned')
p('前一项检验跨页数据传递和退出状态，后一项检验新程序读到的参数及对齐。两者覆盖不同的用户地址访问路径。')
end()
page('二','启动、输入与地址空间的约束','kernel/course_sid.h 第 7–14 行    /    学号 2024302111036')
h('Lab1    启动栈与串口协议')
p('LAB1_STACK_KB = 8。entry.S 第 36 行静态保留 8192 字节供启动使用。该栈在页分配器工作前就要可用，不能把它算成用户进程的栈空间。')
p('LAB1_BANNER_PROTOCOL = 1。console.c 第 64 行在逻辑字符后发点号。下方保留原始串口片段，解码时按字节对读取，直接删除全部点号会误删正文标点。')
log('k.r.e.f. .s.e.l.f.t.e.s.t. .P.A.S.S.|.O.S.L.A.B.1. .s.i.d.=.2.0.2.4.3.0.2.1.1.1.0.3.6. .m.o.d.9.7.=.0.x.1.4.')
h('Lab2    时钟和行缓冲')
p('LAB2_TICK = 2。start.c:32 与 trap.c:88 都按 2 × 100000 设置下一次比较值。这里把倍率放在中断周期中。trap.c:182–189 每收到一次用户时钟中断就累计计数并让出 CPU。')
p('LAB2_BUF_SEMANTICS = 0，LAB2_BUF_SIZE = 32。console.c:106–124 实现行缓冲，普通字符最多占 31 字节，最后一格留给换行。若普通字符填满全部槽位，读者可能一直等不到完整行。')
h('Lab3    物理页和虚拟空洞')
p('LAB3_ALLOC_ORDER = 1，kalloc.c:73–104 从高页向低页分配。LAB3_MEMCAP_DELTA = 12，初始化时扣除 12 页，即 48 KiB。候选页数不足时将上限置零，防止无符号减法回绕。')
p('LAB3_GUARD_PAGES = 1。在映像末端向上对齐后跨过一页再放用户栈。启动页表中 0x1000 和 0x3000 有映射，中间的 0x2000 留空。')
end()
page('二','调度份额与写时复制','kernel/course_sid.h 第 15–18 行    /    运行机会、共享关系与复制次数')
h('Lab4    策略 6 如何兑现票数')
p('LAB4_POLICY_ID = 6 对应本轮的步长调度。proc.c:603–672 从上次槽位之后开始扫描，在 RUNNABLE 集合中取最小 pass。运行返回后增加 stride。票数越多，步长越小。整数除法得到零时取 1，避免进度永久停住。')
p('子进程继承父进程的当前 pass 和步长（proc.c:736–741）。若父进程已经推进了很多轮，而新建子进程总从零起步，反复 fork 就可能使新进程连续获得运行机会。')
log('sh> stride_test|RESULT stride_ratio = 72:218|PASS: stride')
p('票数为 5 + 学号 mod 15 = 6 和 18。实测 218 / 72 ≈ 3.03，落在测试规定的 2.4 至 3.6 区间。这是两个计算进程在采样期内的累计 tick 比。')
h('Lab5    共享页的两条写入路径')
p('LAB5_REFCNT_SCHEME = 1，使用全局物理页引用数组。vm.c:666–696 安装子映射后增引用，撤销父页写权后刷新 TLB。映射失败时拆除已装入的子映射，退还对应引用。')
row('引用数为 1','vm.c:725 附近清除 COW 标志，原页恢复写权限。')
row('引用数大于 1','分配并复制 4096 字节，替换映射，旧页减引用。')
p('LAB5_COW_BUDGET = 188。vm.c:745 在达到阈值时给出诊断并继续复制。LAB5_KILL_SEMANTICS = 0，trap.c:157 在复制前检查 killed，避免为已决定退出的进程分配新页。')
end()
page('二','文件系统的缓存与提交边界','Lab6    /    kernel/course_sid.h 第 19–21 行')
h('12 个槽位能支持多大的事务')
p('LAB6_REPLACE_POLICY = 0，LAB6_BUF_SLOTS = 12。bio.c:30–76 在命中时更新 last_use。在未命中时只考虑引用为零的块，选择最久未用者。若需要写回脏块，先保留旧身份并增加引用，释放全局锁后再等待磁盘，回来后重新查找。')
p('LAB6_LOG_BLOCKS = 36。镜像为日志保留 36 个数据块和 1 个头块。日志数据写出之前，修改过的缓存不能被逐出，因此还要考虑可固定的内存块数量。')
row('固定上限','log_budget.h:7     min(12 − 3, 36) = 9 块')
row('单次操作预留','log_budget.h:8     min(9, MAXOPBLOCKS) = 9 块')
row('每次分段写入','file.c:189     整数除法 (9 − 1 − 1 − 2) / 2 = 2 块')
p('begin_op 在已有操作未结束时再预留 9 块会超限，因此下一项操作要睡眠等待。log_write 对同一块重复修改只登记一次。这里选择保守的空间上界，代价是缩小了并发事务的范围。')
h('恢复时为什么以日志头为准')
p('log.c:142–154 先写数据，再写非零日志头，随后安装到原位并清头。若在写头前断电，磁盘上即使已有部分日志数据，也没有提交依据。若写头后只安装了一半，恢复时仍应覆盖全部目标块。')
p('log.c:54–78 先核验块数、目标范围和重复项，再决定是否重放。此次新镜像启动记录为 header.n=0，正常启动走跳过重放的路径。')
end()
page('三','文件测试为何先通过又失败','缺陷复盘 01    /    lab6-submit → 74afba2')
h('现象与范围')
p('在原始 Lab6 标签上重新构建镜像，运行 fstest。链接、间接块和目录检查全部走完，随后出现没有具体检查项的失败提示。两行输出来自同一次调用。')
log('sh> fstest|FSTEST PASS: fstat, delayed unlink, indirect blocks, nested paths|fstest FAIL: |sh>')
h('从打印顺序反查控制流')
p('user/fstest.c:83 的成功提示位于三个测试函数之后，余下只有 return 0。检查 user/user.ld 可见 ELF 入口是 main。虽然 user/ulib.c 里有 start 包装函数，内核直接把 elf.entry 写入 epc，本次执行不会由 start 调用 main。')
p('用未剥离的基线 ELF 检查符号和退出指令。proc.c:401–404 清零 trapframe 后设置入口和栈，ra 保持为零。main 返回时 a0 为零，跳到零地址的 check，恰好满足失败分支。')
log('riscv64-elf-addr2line -fe user-flat/fstest.elf 0x580 0x0|main    .../user/fstest.c:85    580: 8082  ret|check   .../user/fstest.c:9       0: c111  beqz a0,4')
h('修复与复查')
p('只把自测程序 user/fstest.c:84 的返回改成 exit(0)，保留课程链接脚本。重新生成 fs.img，连续执行三次 fstest，各出现一条成功记录，均返回 sh>，未再出现空白失败项。')
end()
page('三','相同的计时结果掩盖了参数失效','缺陷复盘 02    /    9649bbb → 399d8f3 → 2119b9d')
h('现象：改动宏无法控制时钟周期')
p('回看 Lab2 与 Lab6 的时钟初始化时，发现原 Lab6 的首次设定和周期重装都直接加 200000。当前学号下这个数刚好等于 2 × 100000，所以即使普通调度测试通过，也无法判断周期是否真正来自学号宏。')
row('Lab2   ·   9649bbb','trap.c 中的重装表达式使用 LAB2_TICK × 100000。')
row('Lab6   ·   399d8f3','start.c:31 与 trap.c:88 都把增量写为 200000。')
row('修复   ·   2119b9d','start.c:32 与 trap.c:88 统一按宏计算比较值。')
h('只修一处会留下什么问题')
p('start 在进入 S 态前设定第一次到期时间，clockintr 在每次时钟中断后设定下一次到期时间。只改前者，后续中断不再遵守参数。只改后者，第一次中断仍保留旧周期。定位时需要一并搜索所有 w_stimecmp 调用。')
log('git show 9649bbb:kernel/trap.c | grep w_stimecmp'.replace(' | grep w_stimecmp','')+'|w_stimecmp(r_time() + (uint64)LAB2_TICK * 100000);')
h('验证边界')
p('修复没有改变本学号的数值周期。归档重新编译后，bench 完成 100 轮往返并回收 8 个并发子进程，stride_test 得到 72:218。宏依赖由两个调用点的源码确认，运行数据用于检查原有调度行为是否保留。')
end()
page('四','版本管理与并发取舍','工程实践    /    从交付归档反向验证可复现性')
h('把课程基线和排查改动分开')
p('提交记录依次为 04ea649、9649bbb、ae3982e、f81ea77、27625c1 和 399d8f3。定位计时问题时直接比较 Lab2 与 Lab6 的同名函数，就能看出参数依赖发生了变化。此次没有使用二分定位。')
p('以 lab6-submit 为起点，在独立副本中分别提交退出路径与时钟修改。5c93ce6 通过 export-ignore 排除旧讲义和增量压缩包。把 lab1-6-final 导出后在空目录重建，能发现工作树中存在但没有纳入 Git 的依赖。')
log('make clean && make -j4 && make fs.img|make qemu     # -smp 1, virtio-mmio.force-legacy=false|RESULT avg_fork_wait = 5359|RESULT concurrent_children = 8|PASS: bench')
h('从单核扩展到双核的代价')
p('entry.S 第 9–10 行让非零 hart 进入 park。当前测到的并发是单核交错执行。单核仍会在睡眠和中断处换人，因此检查条件、登记睡眠和释放条件锁之间不能留下丢失唤醒的窗口。')
p('如果启用第二个 hart，先要为每核准备独立启动栈和当前进程状态。两个调度器可能同时看中最小 pass 的进程，必须持进程锁复查 RUNNABLE，再改为 RUNNING。仅保护扫描下标并不能防止重复调度。')
p('当前 cow_lock 覆盖整页复制，容易检查引用与映射的一致性，但会串行化无关缺页。可先测锁等待，再考虑按物理页分锁，同时规定与分配器锁的顺序，并处理跨核失效通知。')
end()
c.save()
