#ifndef PROC_H
#define PROC_H

#include "riscv.h"
#include "spinlock.h"
#include "param.h"

struct file;
struct inode;

struct context {
  uint64 ra;
  uint64 sp;
  uint64 s0;
  uint64 s1;
  uint64 s2;
  uint64 s3;
  uint64 s4;
  uint64 s5;
  uint64 s6;
  uint64 s7;
  uint64 s8;
  uint64 s9;
  uint64 s10;
  uint64 s11;
};

struct cpu {
  struct proc *proc;
  struct context context;
  int noff;
  int intena;
};

struct trapframe {
  uint64 kernel_satp;
  uint64 kernel_sp;
  uint64 kernel_trap;
  uint64 epc;
  uint64 kernel_hartid;
  uint64 ra;
  uint64 sp;
  uint64 gp;
  uint64 tp;
  uint64 t0;
  uint64 t1;
  uint64 t2;
  uint64 s0;
  uint64 s1;
  uint64 a0;
  uint64 a1;
  uint64 a2;
  uint64 a3;
  uint64 a4;
  uint64 a5;
  uint64 a6;
  uint64 a7;
  uint64 s2;
  uint64 s3;
  uint64 s4;
  uint64 s5;
  uint64 s6;
  uint64 s7;
  uint64 s8;
  uint64 s9;
  uint64 s10;
  uint64 s11;
  uint64 t3;
  uint64 t4;
  uint64 t5;
  uint64 t6;
};

typedef char trapframe_must_be_288_bytes[
  sizeof(struct trapframe) == 288 ? 1 : -1
];

enum procstate { UNUSED, USED, SLEEPING, RUNNABLE, RUNNING, ZOMBIE };

struct proc {
  struct spinlock lock;
  enum procstate state;
  void *chan;
  int killed;
  int xstate;
  int pid;
  struct proc *parent;

  uint64 kstack;
  uint64 sz;
  uint64 heap_base;
  pagetable_t pagetable;
  struct trapframe *trapframe;
  struct context context;
  char name[16];
  struct file *ofile[NOFILE];
  struct inode *cwd;

  int cpu_ticks;
  int last_slice_ticks;
  int tickets;
  uint64 stride;
  uint64 pass;
  int cow_copies;
};

extern struct cpu cpus[];

struct cpu *mycpu(void);
struct proc *myproc(void);
void proc_mapstacks(pagetable_t);
void procinit(void);
void userinit(void);
void scheduler(void) __attribute__((noreturn));
void sched(void);
void yield(void);
void sleep(void *, struct spinlock *);
void wakeup(void *);
int proc_exec(struct proc *, const char *, char *const [], int);
int proc_fork(void);
int proc_wait(uint64);
void proc_exit(int) __attribute__((noreturn));
int proc_kill(int);
int proc_schedstat(int, int *, int *);
int proc_setickets(int);
int growproc(int);

#endif
