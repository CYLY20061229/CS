#include "kernel/types.h"
#include "user/user.h"

/*
 * 数组带有初始值且可写，因此位于 ELF 的 .data 段。
 * 前 100 字节是预期输出，第 101 字节是字符串结尾 '\0'。
 */
static char expected[101] =
  "0123456789abcdef"
  "0123456789abcdef"
  "0123456789abcdef"
  "0123456789abcdef"
  "0123456789abcdef"
  "0123456789abcdef"
  "0123";

int
main(void)
{
  /* EAGER sbrk 立即分配并映射两个连续的用户虚拟页。 */
  char *base = sbrk(2 * 4096);
  if (base == (char *)-1) {
    printf("CROSSPAGE FAIL: sbrk\n");
    exit(1);
  }

  /*
   * 缓冲区从第一页的最后一字节开始。
   * 100 字节中第 1 字节位于第一页，其余 99 字节位于第二页。
   */
  char *buf = base + 4095;
  for (int i = 0; i < 100; i++)
    buf[i] = expected[i];

  /*
   * sys_write() 通过 copyin() 读取用户缓冲区。
   * copyin() 处理完第一页的 1 字节后，必须重新查表处理第二页。
   */
  int n = write(1, buf, 100);
  write(1, "\n", 1);

  if (n != 100 || memcmp(buf, expected, 100) != 0) {
    printf("CROSSPAGE FAIL: write n=%d\n", n);
    exit(1);
  }

  /*
   * 把 wait() 的四字节退出状态也放在页边界前一字节。
   * 子进程退出时，内核 copyout() 需跨两页向父进程写回状态。
   */
  char *status_bytes = base + 4095;
  int pid = fork();
  if (pid < 0) {
    printf("CROSSPAGE FAIL: fork\n");
    exit(1);
  }
  if (pid == 0)
    exit(7);

  if (wait((int *)status_bytes) < 0) {
    printf("CROSSPAGE FAIL: wait\n");
    exit(1);
  }

  /*
   * RISC-V 为小端序，整数 7 写回后的四字节应为 07 00 00 00。
   * 逐字节检查可避免在用户态直接进行未对齐的 int 读取。
   */
  if ((uchar)status_bytes[0] != 7 ||
      status_bytes[1] != 0 ||
      status_bytes[2] != 0 ||
      status_bytes[3] != 0) {
    printf("CROSSPAGE FAIL: copyout\n");
    exit(1);
  }

  printf("CROSSPAGE PASS: n=%d status=%d\n",
         n, (uchar)status_bytes[0]);
  exit(0);
}
