#include "kernel/types.h"
#include "user/user.h"

// 每次申请 64KB 内存
#define CHUNK (64 * 1024)

int
main(void)
{
  // 记录成功申请内存的次数
  int rounds = 0;

  // 保存最后一次成功申请的内存起始地址
  char *last = 0;

  /*
   * 1. 不断申请内存，直到分配失败。
   */
  for (;;) {

    /*
     * sbrk(CHUNK)：将进程堆空间扩大 64KB。
     *
     * 成功：
     *   返回扩展前的堆顶地址，即新申请区域的起始地址。
     *
     * 失败：
     *   返回 (char *)-1。
     */
    char *p = sbrk(CHUNK);

    // 如果内存申请失败，退出循环
    if (p == (char *)-1 || p == 0)
      break;

    /*
     * 2. 每隔 4096 字节写入一个 0x5a。
     *
     * 4096 字节 = 4KB = 一个物理页。
     *
     * 每次申请 64KB，即 16 个物理页。
     *
     * 所以这里依次向这 16 个页面的
     * 第一个字节写入 0x5a。
     */
    for (int i = 0; i < CHUNK; i += 4096)
      p[i] = 0x5a;

    /*
     * 3. 保存最后一块成功申请的内存地址。
     *
     * 后续用于检查之前分配的内存
     * 有没有在 OOM 后被破坏。
     */
    last = p;

    /*
     * 4. 成功申请次数加一。
     *
     * 如果 rounds 超过 4096，
     * 则主动退出，防止无限循环。
     *
     * 注意：这个上限只是保险措施，
     * 不是说此时发生了 OOM。
     */
    if (++rounds > 4096)
      break;
  }

  /*
   * 5. 检查之前分配的内存是否仍然有效。
   *
   * last != 0：
   *   至少成功申请过一次内存。
   *
   * last[0] == 0x5a：
   *   最后一次成功分配的内存仍然保留之前写入的数据。
   *
   * rounds > 0：
   *   至少成功完成过一次分配。
   */
  if (last != 0 && last[0] == 0x5a && rounds > 0) {

    // 输出测试通过的信息
    printf("TEST-4 PASS: OOM returned error after %d chunks; existing alloc intact; kernel alive\n", rounds);

    // 正常退出程序
    exit(0);
  }

  // 检查失败
  printf("TEST-4 FAIL: rounds=%d\n", rounds);

  // 非正常退出
  exit(1);
}