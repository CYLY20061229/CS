#include "types.h"
#include "riscv.h"
#include "syscall.h"
#include "vm.h"
#include "proc.h"
#include "param.h"
#include "defs.h"

int console_read(char *, int);
int console_write(const char *, int);
uint ticks_read(void);
int pause_ticks(int);
int copyin(pagetable_t, uint64, void *, uint64, uint64);
int copyout(pagetable_t, uint64, uint64, const void *, uint64);
int copyinstr(pagetable_t, uint64, char *, uint64, uint64);
void *kalloc(void);
void kfree(void *);
uint64 kcow_copy_count(void);
uint64 kshared_count(void);

static uint64
argraw(struct proc *p, int n)
{
  /* uservec 已保存用户寄存器；按 RISC-V ABI 从 a0-a5 取第 n 个原始参数。 */
  switch (n) {
  case 0: return p->trapframe->a0;
  case 1: return p->trapframe->a1;
  case 2: return p->trapframe->a2;
  case 3: return p->trapframe->a3;
  case 4: return p->trapframe->a4;
  case 5: return p->trapframe->a5;
  default: return 0;
  }
}

int
argint(int n)
{
  return (int)argraw(myproc(), n);
}

uint64
argaddr(int n)
{
  return argraw(myproc(), n);
}

int
argstr(int n, char *dst, int max)
{
  struct proc *p = myproc();
  return copyinstr(p->pagetable, p->sz, dst, argaddr(n), max);
}

static long
dispatch(struct proc *p, int num)
{
  /* Common arguments are in a0 and a1. */
  uint64 a0 = argraw(p, 0);
  uint64 a1 = argraw(p, 1);

  /* num 来自用户 a7；本工程直接在此连接各内核实现，没有单独 sysproc.c。 */
  switch (num) {
  case SYS_fork:
    return proc_fork();
  case SYS_exit:
    proc_exit((int)a0);
    return 0;
  case SYS_wait:
    return proc_wait(a0);
  case SYS_kill:
    return proc_kill((int)a0);
  case SYS_read:
    return sys_read();
  case SYS_exec: {
    char name[MAXPATH];
    int len = copyinstr(p->pagetable, p->sz, name, a0, sizeof(name));
    if (len < 0) return -1;
    while (len > 0 && (name[len - 1] == '\n' || name[len - 1] == '\r'))
      name[--len] = 0;

    uchar *argpage = kalloc();
    if (!argpage)
      return -1;
    char **argv = (char **)argpage;
    char *next = (char *)(argv + MAXARG + 1);
    char *end = (char *)argpage + PGSIZE;
    int argc = 0;
    int terminated = a1 == 0;
    while (a1 && argc < MAXARG) {
      uint64 uarg;
      uint64 slot = a1 + (uint64)argc * sizeof(uint64);
      if (slot < a1)
        goto exec_bad;
      if (copyin(p->pagetable, p->sz, &uarg,
                 slot, sizeof(uarg)) < 0)
        goto exec_bad;
      if (uarg == 0) {
        terminated = 1;
        break;
      }
      if (next >= end)
        goto exec_bad;
      int arglen = copyinstr(p->pagetable, p->sz, next, uarg, end - next);
      if (arglen < 0)
        goto exec_bad;
      argv[argc++] = next;
      next += arglen + 1;
    }
    if (!terminated)
      goto exec_bad;
    argv[argc] = 0;
    int result = proc_exec(p, name, argv, argc);
    kfree(argpage);
    return result;

exec_bad:
    kfree(argpage);
    return -1;
  }
  case SYS_getpid:
    return p->pid;
  case SYS_sbrk: {
    uint64 oldsz = p->sz;
    /* Lab3 implements both requested policies eagerly. */
    if ((int)a1 != SBRK_EAGER && (int)a1 != SBRK_LAZY) return -1;
    if (growproc((int)a0) < 0) return -1;
    return oldsz;
  }
  case SYS_uptime:
    return ticks_read();
  case SYS_pause:
    /* a0 是等待 tick 数；pause_ticks 会睡在全局 &ticks 频道。 */
    return pause_ticks((int)a0);
  case SYS_write:
    return sys_write();
  case SYS_open:
    return sys_open();
  case SYS_close:
    return sys_close();
  case SYS_fstat:
    return sys_fstat();
  case SYS_dup:
    return sys_dup();
  case SYS_link:
    return sys_link();
  case SYS_unlink:
    return sys_unlink();
  case SYS_mkdir:
    return sys_mkdir();
  case SYS_chdir:
    return sys_chdir();
  case SYS_mknod:
    return sys_mknod();
  case SYS_crash_at:
    return sys_crash_at();
  case SYS_sync:
    begin_op();
    end_op();
    return 0;
  case SYS_schedstat: {
    /* 先准备内核临时变量，不能直接让 proc_schedstat 写用户指针。 */
    int cpu_ticks;
    int last_slice_ticks;

    /* a0 是目标 PID；该函数持目标锁取得快照，返回前已经释放锁。 */
    if (proc_schedstat((int)a0, &cpu_ticks, &last_slice_ticks) < 0)
      return -1;

    /*
     * 释放目标进程锁后，再把统计结果写到 a1、a2 指向的用户地址。
     * copyout 需要访问调用进程页表，不应放在目标进程锁临界区内。
     */
    if (copyout(p->pagetable, p->sz, a1,
                &cpu_ticks, sizeof(cpu_ticks)) < 0 ||
        copyout(p->pagetable, p->sz, argraw(p, 2),
                &last_slice_ticks, sizeof(last_slice_ticks)) < 0)
      return -1;
    return 0;
  }
  case SYS_time_rdtime:
    /* 读取硬件 time CSR（QEMU virt 通常为 10MHz），与软件 ticks 不同。 */
    return (long)r_time();
  case SYS_setickets:
    /* a0 是新票数；ID6 根据它重算当前进程的 stride。 */
    return proc_setickets((int)a0);
  case SYS_pmc:
    if ((int)a0 == 0)
      return (long)kcow_copy_count();
    if ((int)a0 == 1)
      return (long)kshared_count();
    return -1;
  default:
    return -1;
  }
}

void
syscall(void)
{
  /* 第1段·站3：读取用户 a7 的调用号并交给 dispatch 查表分发。 */
  /* usertrap 在识别到 ecall 后调用这里，origin 是发起调用的进程。 */
  struct proc *origin = myproc();

  /* 按 RISC-V 系统调用约定，a7 保存调用号。 */
  int num = (int)origin->trapframe->a7;

  /* dispatch 从 a0-a5 取参数，并执行调用号对应的内核函数。 */
  long result = dispatch(origin, num);

  /*
   * 普通系统调用返回到同一进程时，把结果写回用户 a0。
   * userret 恢复 trapframe 后，用户程序会把该值看作函数返回值。
   */
  if (myproc() == origin)
    origin->trapframe->a0 = (uint64)result;
}
