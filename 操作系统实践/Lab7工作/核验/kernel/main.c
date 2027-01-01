#include "types.h"
#include "course_sid.h"
#include "lab1.h"
#include "proc.h"
#include "defs.h"

void plicinit(void);
void scheduler(void) __attribute__((noreturn));
void kinit(void);
void kref_selftest(void);
void cowinit(void);
void kvminit(void);
void kvminithart(void);
void trapinit(void);
extern char kernelvec[];

void __attribute__((noreturn))
main(void)
{
  kinit(); //kalloc.c 记录最高可分配页号 highest_free，最后将所有可分配页的状态 allocated[i] 初始化为 0（空闲），供后续 kalloc() 分配使用。
  kref_selftest();
  cowinit();
  kvminit();//vm.c kalloc 一页作为 kernel_pagetable 根页表 映射
  kvminithart(); //将 kvminit() 创建好的内核页表加载到 CPU 的 satp 寄存器中，启用 Sv39 虚拟地址转换，并通过 sfence_vma() 同步地址翻译缓存。
  procinit(); //清空 proc_table；→ 为每个 PCB 记录已经映射好的 KSTACK(i) 虚拟地址。
  trapinit();
  w_stvec((uint64)kernelvec);

  printf("OSLAB1 sid=%lu mod97=0x%x\n",
         (uint64)COURSE_SID, (unsigned int)(COURSE_SID % 97));
  printf("selftest zero=%d neg=%d min=%d intmax=%d max=%u hex=%x empty=[%s]\n",
         0, -1, (-2147483647 - 1), 2147483647, 4294967295U, 0, "");
  printf("selftest long=%s\n",
         "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"
         "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789");

  uartinit(); //配置 UART 收发
  plicinit(); //允许 UART 外部中断
  binit();
  iinit();
  fileinit();
  virtio_disk_init();
  userinit(); //创建并加载第一个 Shell
  scheduler(); //进入调度器，由 forkret 第一次切入用户态
}
