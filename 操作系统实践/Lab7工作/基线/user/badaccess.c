#include "kernel/types.h"
#include "user/user.h"

/*
 * volatile 防止编译器把 TEST-3b 中的越界读取优化掉。
 * 只有真正执行该 load 指令，CPU 才会根据页表产生 Load Page Fault。
 */
static volatile int sink;

int
main(void)
{
  /*
   * TEST-3a：验证用户代码页不可写。
   *
   * 父进程负责 wait 并检查退出状态；子进程负责执行非法访问。
   * 这样子进程被内核终止后，测试主进程仍可以继续运行。
   */
  int pid = fork();
  if (pid == 0) {
    /*
     * 虚拟地址 0 是用户程序代码页的起始地址。
     * 代码页权限为 r-xu，没有 PTE_W，因此该写入应触发
     * Store Page Fault（scause=15/0xf），然后被 usertrap 终止。
     */
    *(int *)0 = 1;

    /* 如果运行到这里，说明代码页被错误设置了写权限。 */
    printf("TEST-3a FAIL: write to 0 survived\n");
    exit(0);
  }

  /* 父进程等待 TEST-3a 子进程，并取得它的退出状态。 */
  int st;
  wait(&st);

  /* usertrap 因非法访问调用 proc_exit(-1)，因此 st 应为非 0。 */
  if (st != 0)
    printf("TEST-3a PASS: wild write killed (status=%d)\n", st);
  else
    printf("TEST-3a FAIL: child exited normally after wild write\n");

  /*
   * TEST-3b：验证访问 sbrk 合法堆边界之外的未映射地址会被拦截。
   * 再创建一个独立子进程，避免它被终止时影响测试主进程。
   */
  pid = fork();
  if (pid == 0) {
    /*
     * EAGER sbrk 立即分配并映射一页，返回扩展前的堆顶。
     * 在当前 badaccess 布局中，p 通常是 0x4000，合法新页为
     * [0x4000, 0x5000)。
     */
    char *p = sbrk(4096);

    /*
     * 8192 = 0x2000，因此当 p=0x4000 时实际读取地址为 0x6000。
     * 该地址超过新堆顶 0x5000 且没有有效 PTE，应触发
     * Load Page Fault（scause=13/0xd）。
     */
    sink = p[8192];

    /* 如果运行到这里，说明未映射的越界读取没有被拦截。 */
    printf("TEST-3b FAIL: read beyond sbrk survived\n");
    exit(0);
  }

  /* 父进程回收 TEST-3b 子进程并检查非正常退出状态。 */
  wait(&st);
  if (st != 0)
    printf("TEST-3b PASS: beyond-sbrk access killed (status=%d)\n", st);
  else
    printf("TEST-3b FAIL: beyond-sbrk access survived\n");

  /* 两项子测试都完成，badaccess 主进程正常退出并返回 Shell。 */
  exit(0);
}
