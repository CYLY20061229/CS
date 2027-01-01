#include "types.h"
#include "riscv.h"
#include "memlayout.h"
#include "param.h"
#include "course_sid.h"
#include "elf.h"
#include "defs.h"
#include "file.h"
#include "stat.h"
#include "proc.h"
#include "spinlock.h"

void *kalloc(void);
void kfree(void *);
pagetable_t uvmcreate(void);
uint64 uvmalloc(pagetable_t, uint64, uint64, int);
uint64 uvmdealloc(pagetable_t, uint64, uint64);
void uvmfree(pagetable_t, uint64);
void uvmunmap(pagetable_t, uint64, uint64, int);
int uvmcopy(pagetable_t, pagetable_t, uint64);
int mappages(pagetable_t, uint64, uint64, uint64, int);
uint64 walkaddr(pagetable_t, uint64);
int copyout(pagetable_t, uint64, uint64, const void *, uint64);
void dump_pagetable(pagetable_t);
void printf(const char *, ...);
void user_enter(void) __attribute__((noreturn));
void swtch(struct context *, struct context *);

extern char trampoline[];

struct cpu cpus[NCPU];
static struct proc proc_table[NPROC];
static struct proc *initproc;
static struct spinlock wait_lock;
static int next_pid = 1;

#define DEFAULT_TICKETS (7 + COURSE_SID % 13)
#define STRIDE_SCALE 1000

static void
bytes_zero(void *dst, uint64 n)
{
  uchar *p = dst;
  while (n--)
    *p++ = 0;
}


static uint64
string_length(const char *s)
{
  uint64 n = 0;
  while (s[n])
    n++;
  return n;
}

static void
name_copy(char dst[16], const char *src)
{
  int i;
  for (i = 0; i < 15 && src[i]; i++)
    dst[i] = src[i];
  dst[i] = 0;
}

static void __attribute__((noreturn))
proc_panic(const char *why)
{
  intr_off();
  printf("panic: %s\n", why);
  for (;;)
    asm volatile("wfi");
}

struct cpu *
mycpu(void)
{
  return &cpus[r_tp()];
}

struct proc *
myproc(void)
{
  push_off();
  struct proc *p = mycpu()->proc;
  pop_off();
  return p;
}

void
proc_mapstacks(pagetable_t table)
{
  for (int i = 0; i < NPROC; i++) {
    void *page = kalloc();
    if (!page || mappages(table, KSTACK(i), PGSIZE, (uint64)page,
                          PTE_R | PTE_W) < 0)
      proc_panic("proc_mapstacks");
  }
}

void
procinit(void)
{
  bytes_zero(cpus, sizeof(cpus));
  bytes_zero(proc_table, sizeof(proc_table));
  initlock(&wait_lock, "wait_lock");
  for (int i = 0; i < NPROC; i++) {
    initlock(&proc_table[i].lock, "proc");
    proc_table[i].state = UNUSED;
    proc_table[i].kstack = KSTACK(i);
  }
}

static pagetable_t
proc_pagetable(struct proc *p)
{
  pagetable_t table = uvmcreate();
  if (!table)
    return 0;
  if (mappages(table, TRAMPOLINE, PGSIZE, (uint64)trampoline,
               PTE_R | PTE_X) < 0)
    goto fail;
  if (mappages(table, TRAPFRAME, PGSIZE, (uint64)p->trapframe,
               PTE_R | PTE_W) < 0) {
    uvmunmap(table, TRAMPOLINE, 1, 0);
    goto fail;
  }
  return table;

fail:
  uvmfree(table, 0);
  return 0;
}

static void
proc_freepagetable(pagetable_t table, uint64 sz)
{
  uvmunmap(table, TRAMPOLINE, 1, 0);
  uvmunmap(table, TRAPFRAME, 1, 0);
  uvmfree(table, sz);
}

/* p->lock must be held. */
static void
freeproc(struct proc *p)
{
  if (p->pagetable)
    proc_freepagetable(p->pagetable, p->sz);
  if (p->trapframe)
    kfree(p->trapframe);

  struct spinlock lock = p->lock;
  uint64 kstack = p->kstack;
  bytes_zero(p, sizeof(*p));
  p->lock = lock;
  p->kstack = kstack;
  p->state = UNUSED;
}

/*
 * allocproc()：从进程表挖一个 UNUSED 槽位并配齐“入场三大件”。
 *
 * 1. 分配 PID、trapframe 和用户页表；
 * 2. 初始化本学号 ID6 步长调度的 tickets/stride/pass；
 * 3. 预造首次内核 context：ra=forkret，sp=该进程内核栈顶。
 *
 * 返回时故意仍持有 p->lock。调用者完成其余初始化、把状态改为
 * RUNNABLE 后才释放，避免半初始化进程被 scheduler() 选中。
 */
static struct proc *
allocproc(void)
{
  /*
   * 进程表是固定大小的数组，最多同时容纳 NPROC 个进程。
   * 从 0 号槽开始逐个寻找当前没有被使用的 PCB。
   */
  for (int i = 0; i < NPROC; i++) {
    /* p 指向本轮准备检查的进程控制块。 */
    struct proc *p = &proc_table[i];

    /*
     * state、PID、页表和调度字段都属于该进程的共享状态。
     * 必须先取得 p->lock，才能检查并占用这个槽位。
     */
    acquire(&p->lock);

    /*
     * 不是 UNUSED，说明该槽位已经属于其他进程。
     * 释放它的锁，然后继续检查下一个槽位。
     */
    if (p->state != UNUSED) {
      release(&p->lock);
      continue;
    }

    /*
     * 找到了空槽位，立即改成 USED。
     * 此时进程还不能运行，但其他 allocproc 已不能重复选中该槽位。
     */
    p->state = USED;

    /*
     * next_pid 保存下一个可用的进程号。
     * 本进程取得当前值，随后 next_pid 自增，供下一个进程使用。
     */
    p->pid = next_pid++;

    /*
     * 初始化本学号 ID6 步长调度所需的数据：
     * tickets 表示进程权重；默认值是 7 + 学号 % 13，即 17。
     */
    p->tickets = DEFAULT_TICKETS;

    /*
     * stride 与 tickets 成反比。票数越多，stride 越小，
     * 每次运行后 pass 增长越慢，因此将来被选中的次数越多。
     */
    p->stride = STRIDE_SCALE / p->tickets;

    /*
     * 内核只使用整数。若票数大于 STRIDE_SCALE，整数除法可能得到 0；
     * stride 至少设为 1，防止 pass 永远不增长而独占 CPU。
     */
    if (p->stride == 0)
      p->stride = 1;

    /*
     * 为进程分配一页物理内存作为 trapframe。
     * trapframe 保存用户态全部寄存器，并记录返回用户态需要的内核信息。
     */
    p->trapframe = (struct trapframe *)kalloc();

    /*
     * 物理页不足时，撤销这个半成品进程：
     * freeproc 恢复 UNUSED，随后释放 p->lock，返回 0 表示创建失败。
     */
    if (!p->trapframe) {
      freeproc(p);
      release(&p->lock);
      return 0;
    }

    /*
     * kalloc 返回的页可能残留旧数据，必须整页清零。
     * 这也让尚未显式设置的用户寄存器初值全部为 0。
     */
    bytes_zero(p->trapframe, PGSIZE);

    /*
     * 创建该进程自己的 Sv39 用户页表。
     * proc_pagetable 除根页表外，还会映射共享的 TRAMPOLINE，
     * 并把刚分配的 trapframe 映射到固定虚拟地址 TRAPFRAME。
     */
    p->pagetable = proc_pagetable(p);

    /* 页表创建失败时，同样释放 trapframe、页表残留和进程槽位。 */
    if (!p->pagetable) {
      freeproc(p);
      release(&p->lock);
      return 0;
    }

    /*
     * context 保存“内核执行流”的 14 个 callee-saved 寄存器。
     * 新进程从未运行过，没有可恢复的旧 context，所以先全部清零。
     */
    bytes_zero(&p->context, sizeof(p->context));

    /* forkret 是新进程第一次被调度时的内核入口。 */
    extern void forkret(void);

    /*
     * swtch 恢复该 context 后会执行 ret，因此把 ra 预设为 forkret，
     * ret 就会像从普通函数返回一样跳到 forkret 开始执行。
     */
    p->context.ra = (uint64)forkret;

    /*
     * RISC-V 栈向低地址增长，p->kstack + PGSIZE 是本进程内核栈顶。
     * swtch 恢复 sp 后，新进程便拥有独立的内核调用栈。
     */
    p->context.sp = p->kstack + PGSIZE;

    /*
     * 成功返回 PCB，但仍然持有 p->lock。
     * userinit/proc_fork 还要装入程序或复制父进程，并最终置 RUNNABLE；
     * 初始化完成后由它们释放锁，调度器才可能选中该进程。
     */
    return p;
  }

  /* 所有 NPROC 个槽位都在使用，进程表已满。 */
  return 0;
}

static int
elf_permissions(uint flags)
{
  int perm = 0;
  if (flags & ELF_PROG_FLAG_WRITE)
    perm |= PTE_W;
  if (flags & ELF_PROG_FLAG_EXEC)
    perm |= PTE_X;
  return perm;
}

static int
load_segment(pagetable_t table, struct inode *ip, const struct proghdr *ph)
{
  for (uint64 i = 0; i < ph->filesz; i += PGSIZE) {
    uint64 pa = walkaddr(table, ph->vaddr + i);
    uint n = ph->filesz - i > PGSIZE ? PGSIZE : ph->filesz - i;
    if (!pa || readi(ip, 0, pa, ph->off + i, n) != (int)n)
      return -1;
  }
  return 0;
}

int
proc_exec(struct proc *p, const char *name, char *const argv[], int argc)
{
  struct elfhdr elf;
  pagetable_t table = 0;
  uint64 sz = 0;
  begin_op();
  struct inode *ip = namei((char *)name);
  if (!ip) {
    end_op();
    return -1;
  }
  ilock(ip);
  if (ip->type != T_FILE ||
      readi(ip, 0, (uint64)&elf, 0, sizeof(elf)) != sizeof(elf) ||
      elf.magic != ELF_MAGIC || elf.phentsize != sizeof(struct proghdr) ||
      elf.phoff > ip->size ||
      (uint64)elf.phnum * sizeof(struct proghdr) > ip->size - elf.phoff)
    goto bad;
  table = proc_pagetable(p);
  if (!table)
    goto bad;
  int entry_ok = 0;
  for (int i = 0; i < elf.phnum; i++) {
    struct proghdr ph;
    if (readi(ip, 0, (uint64)&ph, elf.phoff + (uint64)i * sizeof(ph), sizeof(ph)) != sizeof(ph))
      goto bad;
    if (ph.type != ELF_PROG_LOAD || !ph.memsz)
      continue;
    if (ph.memsz < ph.filesz || ph.vaddr % PGSIZE ||
        ph.vaddr < PGROUNDUP(sz) || ph.vaddr >= TRAPFRAME ||
        ph.memsz > TRAPFRAME - ph.vaddr ||
        ph.off > ip->size || ph.filesz > ip->size - ph.off)
      goto bad;
    uint64 next = uvmalloc(table, sz, ph.vaddr + ph.memsz, elf_permissions(ph.flags));
    if (!next)
      goto bad;
    sz = next;
    if (load_segment(table, ip, &ph) < 0)
      goto bad;
    if ((ph.flags & ELF_PROG_FLAG_EXEC) && elf.entry >= ph.vaddr && elf.entry < sz)
      entry_ok = 1;
  }
  if (!entry_ok)
    goto bad;
  iunlockput(ip);
  end_op();
  ip = 0;

  uint64 stack_base =
    PGROUNDUP(sz) + (uint64)LAB3_GUARD_PAGES * PGSIZE;
  uint64 stack_top = stack_base + USERSTACK * PGSIZE;
  if (stack_top > TRAPFRAME || !uvmalloc(table, stack_base, stack_top, PTE_W))
    goto bad;
  sz = stack_top;

  uint64 sp = stack_top;
  uint64 ustack[MAXARG + 1];
  for (int i = 0; i < argc; i++) {
    uint64 n = string_length(argv[i]) + 1;
    if (n > sp - stack_base)
      goto bad;
    sp = (sp - n) & ~15UL;
    if (sp < stack_base || copyout(table, stack_top, sp, argv[i], n) < 0)
      goto bad;
    ustack[i] = sp;
  }
  ustack[argc] = 0;
  uint64 argv_bytes = (uint64)(argc + 1) * sizeof(uint64);
  if (argv_bytes > sp - stack_base)
    goto bad;
  sp = (sp - argv_bytes) & ~15UL;
  if (sp < stack_base ||
      copyout(table, stack_top, sp, ustack, argv_bytes) < 0)
    goto bad;

  pagetable_t oldtable = p->pagetable;
  uint64 oldsz = p->sz;
  p->pagetable = table;
  p->sz = stack_top;
  p->heap_base = stack_top;
  bytes_zero(p->trapframe, sizeof(*p->trapframe));
  p->trapframe->epc = elf.entry;
  p->trapframe->sp = sp;
  p->trapframe->a1 = sp;
  name_copy(p->name, name);
  if (oldtable)
    proc_freepagetable(oldtable, oldsz);
  return argc;

bad:
  if (table)
    proc_freepagetable(table, sz);
  if (ip) {
    iunlockput(ip);
    end_op();
  }
  return -1;
}

void
userinit(void)
{
  struct proc *p = allocproc();
  if (!p)
    proc_panic("userinit");
  initproc = p;
  p->state = RUNNABLE;
  release(&p->lock);
}

void
forkret(void)
{
  /* swtch 首次恢复的新进程从 context.ra 指定的 forkret 开始。 */
  struct proc *p = myproc();

  /*
   * scheduler 切入进程时跨 swtch 持有 p->lock。
   * 新进程没有从 sched 返回的机会，所以必须在这里第一次释放该锁。
   */
  release(&p->lock);

  if (p == initproc) {
    intr_on();
#ifdef LAB6_SELFTEST
    bio_selftest();
#endif
    fsinit(ROOTDEV);
#ifdef LAB6_SELFTEST
    log_selftest();
#endif
    begin_op();
    p->cwd = namei("/");
    end_op();
    struct file *input = filealloc();
    struct file *output = filealloc();
    if (!p->cwd || !input || !output)
      proc_panic("root process setup");
    input->type = output->type = FD_DEVICE;
    input->major = output->major = CONSOLE;
    input->readable = output->writable = 1;
    p->ofile[0] = input;
    p->ofile[1] = output;
    p->ofile[2] = filedup(output);
    char *argv[] = {"/sh", 0};
    int argc = proc_exec(p, "/sh", argv, 1);
    if (argc < 0)
      proc_panic("could not exec /sh");
    p->trapframe->a0 = argc;
    dump_pagetable(p->pagetable);
  }

  /* 准备 trapframe，并经 trampoline/userret 第一次进入用户态。 */
  user_enter();
}

void
sched(void)
{
  /* 取得当前进程和当前 CPU，后面要在二者的 context 之间切换。 */
  struct proc *p = myproc();
  struct cpu *c = mycpu();

  /* 铁律 1：p->lock 要跨越 swtch，保护状态和该进程内核栈。 */
  if (!holding(&p->lock))
    proc_panic("sched p->lock");

  /* 铁律 2：noff==1 表示除 p->lock 外没有带着其他自旋锁切走。 */
  if (c->noff != 1)
    proc_panic("sched locks");

  /* 铁律 3：调用 sched 前必须先离开 RUNNING 状态。 */
  if (p->state == RUNNING)
    proc_panic("sched running");

  /* 铁律 4：context 切换期间必须保持中断关闭。 */
  if (intr_get())
    proc_panic("sched interruptible");

  /*
   * intena 记录该进程进入关中断区之前的状态。
   * 切走后同一 CPU 会运行其他进程，所以先保存当前进程的值。
   */
  int intena = c->intena;

  /*
   * 把当前内核现场存入 p->context，再从 c->context 恢复调度器现场。
   * 将来调度器重新切入本进程时，这个调用才会返回。
   */
  swtch(&p->context, &c->context);

  /* 恢复属于本进程的中断前状态。 */
  c->intena = intena;
}

void
yield(void)
{
  /* 找到正在当前 CPU 上运行、准备让出时间片的进程。 */
  struct proc *p = myproc();

  /* 修改 state 和切换内核栈前必须取得当前进程锁。 */
  acquire(&p->lock);

  /* 仍可继续运行，只是暂时让出 CPU，所以重新进入就绪态。 */
  p->state = RUNNABLE;

  /* 保存本进程 context，切回 scheduler；重新被选中后从这里返回。 */
  sched();

  /* scheduler 把执行权交回来后，当前进程接棒释放跨切换持有的锁。 */
  release(&p->lock);
}

void
sleep(void *chan, struct spinlock *lk)
{
  /* 第1段·站5公共机制：console_read 用本函数让 Shell 原子进入 SLEEPING。 */
  /* 当前进程将睡眠；调用者进入时已经持有条件锁 lk。 */
  struct proc *p = myproc();

  if (lk != &p->lock) {
    /*
     * 必须先取得 p->lock，再释放条件锁 lk。
     * wakeup 也要取得 p->lock，因此它不可能从两步之间漏过本进程。
     */
    acquire(&p->lock);
    release(lk);
  }

  /* 记录等待条件的频道，wakeup 用 chan 判断该叫醒谁。 */
  p->chan = chan;

  /* 状态改为 SLEEPING 后，scheduler 不会把本进程当作就绪进程。 */
  p->state = SLEEPING;

  /* 持 p->lock 切回调度器；被 wakeup 改成 RUNNABLE 后才会再次返回。 */
  sched();

  /* 已经醒来，不再等待原频道。 */
  p->chan = 0;

  if (lk != &p->lock) {
    /* 结束对睡眠状态的保护，然后恢复调用者原来持有条件锁的约定。 */
    release(&p->lock);
    acquire(lk);
  }
}

void
wakeup(void *chan)
{
  /* 第1段·站7公共机制：consoleintr 用本函数把同频道睡眠者改回 RUNNABLE。 */
  /* 记录当前进程，扫描时避免对自己可能已持有的 p->lock 重复加锁。 */
  struct proc *self = myproc();

  /* 一个频道上可能有多个睡眠者，因此扫描整个进程表而不是找到一个就停。 */
  for (int i = 0; i < NPROC; i++) {
    struct proc *p = &proc_table[i];

    /* 当前进程不会是本次要唤醒的目标，并可避免锁重入。 */
    if (p == self)
      continue;

    /* state 和 chan 都受目标进程自己的锁保护。 */
    acquire(&p->lock);

    /* 只有“正在睡眠且频道相同”才满足唤醒条件。 */
    if (p->state == SLEEPING && p->chan == chan)
      p->state = RUNNABLE;

    release(&p->lock);
  }
}

void
scheduler(void)
{
  /* 每个 CPU 保存自己的 scheduler context 和当前进程指针。 */
  struct cpu *c = mycpu();
  c->proc = 0;

  /* rr 记录上次选中的槽位；同 pass 时从下一槽开始，避免偏爱低下标。 */
  int rr = -1;

  for (;;) {
    /* 扫描和空闲等待期间开中断，否则所有进程睡眠时无法被设备叫醒。 */
    intr_on();

    /* chosen 保存本轮候选进程，best 保存目前见到的最小 pass。 */
    struct proc *chosen = 0;
    uint64 best = ~0UL;
    int chosen_index = -1;

    /* 第一阶段：从 rr 下一项开始扫描所有 PCB。 */
    for (int n = 0; n < NPROC; n++) {
      int i = (rr + 1 + n) % NPROC;
      struct proc *p = &proc_table[i];

      /* 读取 state/pass 时短暂取得目标进程锁。 */
      acquire(&p->lock);

      /* ID6 步长策略：在全部 RUNNABLE 进程中选择 pass 最小者。 */
      if (p->state == RUNNABLE && p->pass < best) {
        best = p->pass;
        chosen = p;
        chosen_index = i;
      }

      release(&p->lock);
    }

    /* 没有就绪进程时停止执行指令，等待下一次中断。 */
    if (!chosen) {
      intr_on();
      asm volatile("wfi");
      continue;
    }

    /*
     * 第二阶段：重新锁住候选进程。
     * 扫描时已经放过锁，所以正式切入前必须再次确认它仍然 RUNNABLE。
     */
    acquire(&chosen->lock);
    if (chosen->state != RUNNABLE) {
      release(&chosen->lock);
      continue;
    }

    /* 记住本轮位置，供下次同 pass 的轮转选择使用。 */
    rr = chosen_index;

    /* 进程即将占用 CPU，状态从 RUNNABLE 变为 RUNNING。 */
    chosen->state = RUNNING;

    /* 新时间片开始，连续运行 tick 从 0 重新统计。 */
    chosen->last_slice_ticks = 0;

    /* trap、myproc 等路径通过 c->proc 找到当前正在运行的进程。 */
    c->proc = chosen;

    /*
     * 保存 scheduler context，恢复 chosen context 并切到它的内核栈。
     * chosen 以后调用 sched() 时，这个 swtch 才会返回。
     */
    swtch(&c->context, &chosen->context);

    /* 进程已经让出、睡眠或退出，CPU 暂时不属于任何进程。 */
    c->proc = 0;

    /* 本次获得过一次运行机会，按其 stride 推进虚拟运行进度。 */
    chosen->pass += chosen->stride;

    /* p->lock 跨越 swtch 保护内核栈，由调度器在返回后释放。 */
    release(&chosen->lock);
  }
}

int
growproc(int n)
{
  struct proc *p = myproc();
  uint64 oldsz = p->sz;
  uint64 newsz;
  if (n > 0) {
    newsz = oldsz + (uint)n;
    if (newsz < oldsz ||
        !uvmalloc(p->pagetable, oldsz, newsz, PTE_W))
      return -1;
  } else if (n < 0) {
    uint64 amount = (uint64)(-(long)n);
    newsz = amount > oldsz - p->heap_base ?
      p->heap_base : oldsz - amount;
    uvmdealloc(p->pagetable, oldsz, newsz);
  } else {
    return 0;
  }
  p->sz = newsz;
  return 0;
}

int
proc_fork(void)
{
  /* fork 的复制源就是当前调用系统调用的父进程。 */
  struct proc *parent = myproc();

  /* 先取得一个带 trapframe、页表和首次 context 的子进程 PCB。 */
  struct proc *child = allocproc();
  if (!child)
    return -1;

  /* 把父进程已有的用户页逐页复制进子进程页表。 */
  if (uvmcopy(parent->pagetable, child->pagetable, parent->sz) < 0) {
    /* 中途失败则回收 allocproc 创建的全部资源。 */
    freeproc(child);
    release(&child->lock);
    return -1;
  }

  /* 子进程拥有与父进程同样大小的用户地址空间和堆起点。 */
  child->sz = parent->sz;
  child->heap_base = parent->heap_base;

  /* 复制用户寄存器现场，使子进程从父进程执行 fork 后的位置继续。 */
  *child->trapframe = *parent->trapframe;

  /* RISC-V 返回值在 a0：子进程看到 fork() 返回 0。 */
  child->trapframe->a0 = 0;
  for (int i = 0; i < NOFILE; i++)
    if (parent->ofile[i])
      child->ofile[i] = filedup(parent->ofile[i]);
  child->cwd = idup(parent->cwd);

  /*
   * 继承父进程的步长调度参数和当前 pass。
   * 若新进程从 pass=0 开始，可能在追上其他进程前连续独占 CPU。
   */
  child->tickets = parent->tickets;
  child->stride = parent->stride;
  child->pass = parent->pass;

  /* 当前实现也继承父进程的程序名，便于调试和观察。 */
  name_copy(child->name, parent->name);

  /* parent 指针属于父子关系，统一由 wait_lock 保护。 */
  acquire(&wait_lock);
  child->parent = parent;
  release(&wait_lock);

  /* 父进程的 fork 返回值是新子进程 PID。 */
  int pid = child->pid;

  /* 初始化全部完成，子进程现在才可以进入调度器候选集合。 */
  child->state = RUNNABLE;

  /* allocproc 返回时一直持有 child->lock，到这里才安全释放。 */
  release(&child->lock);
  return pid;
}

int
proc_wait(uint64 status_addr)
{
  /* wait 只回收当前进程自己的孩子。 */
  struct proc *parent = myproc();

  /* wait_lock 保护 parent 关系以及 wait/exit 的检查与唤醒次序。 */
  acquire(&wait_lock);

  /* 被唤醒后必须重新扫描，因为醒来不保证一定已有 ZOMBIE。 */
  for (;;) {
    /* havekids 区分“有孩子但没退出”和“根本没有孩子”。 */
    int havekids = 0;

    /* 扫描进程表寻找 parent 指向自己的子进程。 */
    for (int i = 0; i < NPROC; i++) {
      struct proc *child = &proc_table[i];
      if (child->parent != parent)
        continue;

      /* child->state、xstate 和资源释放都受 child->lock 保护。 */
      acquire(&child->lock);
      havekids = 1;

      /* 只有 ZOMBIE 已经永久离开 CPU，资源才可以安全回收。 */
      if (child->state == ZOMBIE) {
        int pid = child->pid;
        int status = child->xstate;

        /* 用户传入非零地址时，把子进程退出码写回父进程用户空间。 */
        if (status_addr &&
            copyout(parent->pagetable, parent->sz, status_addr,
                    &status, sizeof(status)) < 0) {
          release(&child->lock);
          release(&wait_lock);
          return -1;
        }

        /* 回收页表、trapframe 和 PCB，状态最终恢复为 UNUSED。 */
        freeproc(child);
        release(&child->lock);
        release(&wait_lock);
        return pid;
      }
      release(&child->lock);
    }

    /* 没有孩子或父进程已被 kill，就没有继续等待的意义。 */
    if (!havekids || parent->killed) {
      release(&wait_lock);
      return -1;
    }

    /*
     * 有孩子但尚未退出：睡在 parent 自身这个频道。
     * proc_exit 会对同一 parent 指针调用 wakeup。
     */
    sleep(parent, &wait_lock);
  }
}

void
proc_exit(int status)
{
  /* 当前进程就是即将退出、转成 ZOMBIE 的进程。 */
  struct proc *p = myproc();

  /* 初始进程负责收养孤儿，不能允许它退出。 */
  if (p == initproc)
    proc_panic("init exiting");

  for (int i = 0; i < NOFILE; i++) {
    struct file *f = p->ofile[i];
    if (f) {
      p->ofile[i] = 0;
      fileclose(f);
    }
  }
  begin_op();
  iput(p->cwd);
  p->cwd = 0;
  end_op();

  /* parent 关系、wait 检查和退出唤醒统一由 wait_lock 串行化。 */
  acquire(&wait_lock);

  /* 把自己的所有孩子过继给 initproc，避免形成无人 wait 的孤儿。 */
  for (int i = 0; i < NPROC; i++) {
    struct proc *child = &proc_table[i];
    if (child->parent == p) {
      child->parent = initproc;

      /* 若 initproc 正在 wait，通知它重新扫描新收养的孩子。 */
      wakeup(initproc);
    }
  }

  /* 父进程的 proc_wait 睡在 parent 指针频道上，这里将它叫醒。 */
  wakeup(p->parent);

  /* 修改自己的退出码和状态前取得 p->lock，并让它跨越 sched。 */
  acquire(&p->lock);
  p->xstate = status;
  p->state = ZOMBIE;

  /* 父子关系和 ZOMBIE 状态已经原子发布，可以释放 wait_lock。 */
  release(&wait_lock);

  /*
   * 永久切回调度器。这里不能 freeproc，因为仍在使用本进程内核栈；
   * 页表、trapframe 和 PCB 将由父进程 wait 时回收。
   */
  sched();

  /* ZOMBIE 不应再被调度；若 sched 意外返回，立即暴露内核错误。 */
  proc_panic("zombie exit");
}

int
proc_kill(int pid)
{
  /* PID 没有直接索引，所以扫描进程表查找目标。 */
  for (int i = 0; i < NPROC; i++) {
    struct proc *p = &proc_table[i];

    /* PID、state 和 killed 都在目标 p->lock 下检查或修改。 */
    acquire(&p->lock);

    /* UNUSED 不存在，ZOMBIE 已退出，两者都不能再接收 kill。 */
    if (p->pid == pid && p->state != UNUSED && p->state != ZOMBIE) {
      /* 只设置终止标志，不在别人的内核栈仍可能运行时释放其资源。 */
      p->killed = 1;

      /* 睡眠进程必须先叫醒，才能运行到 usertrap 的 killed 检查点。 */
      if (p->state == SLEEPING)
        p->state = RUNNABLE;

      release(&p->lock);
      return 0;
    }

    release(&p->lock);
  }

  /* 没找到仍存活的目标 PID。 */
  return -1;
}

int
proc_schedstat(int pid, int *cpu_ticks, int *last_slice_ticks)
{
  /* pid=-1 是接口约定，表示查询调用进程自己。 */
  struct proc *self = myproc();
  if (pid == -1)
    pid = self->pid;

  /* 扫描进程表寻找仍然存活的目标 PID。 */
  for (int i = 0; i < NPROC; i++) {
    struct proc *p = &proc_table[i];

    /* 统计字段会被时钟中断和调度器更新，读取时要持目标进程锁。 */
    acquire(&p->lock);
    if (p->pid == pid && p->state != UNUSED && p->state != ZOMBIE) {
      /* 这里只复制到内核临时变量，不在持锁期间访问用户页表。 */
      *cpu_ticks = p->cpu_ticks;
      *last_slice_ticks = p->last_slice_ticks;

      /* 释放锁后，syscall.c 才会把两个值 copyout 到用户空间。 */
      release(&p->lock);
      return 0;
    }

    release(&p->lock);
  }

  /* 目标不存在或已经退出。 */
  return -1;
}

int
proc_setickets(int tickets)
{
  /* 票数代表正权重，0 或负数没有合法调度含义。 */
  if (tickets < 1)
    return -1;

  /* setickets 只修改调用进程自己的步长参数。 */
  struct proc *p = myproc();

  /* scheduler 会读取这些字段，因此修改时取得 p->lock。 */
  acquire(&p->lock);
  p->tickets = tickets;

  /* ID6：票数越多，stride 越小，pass 增长越慢，获得 CPU 越频繁。 */
  p->stride = STRIDE_SCALE / (uint64)tickets;

  /* 防止大票数经整数除法得到 0，导致 pass 永远不前进。 */
  if (p->stride == 0)
    p->stride = 1;

  release(&p->lock);
  return 0;
}
