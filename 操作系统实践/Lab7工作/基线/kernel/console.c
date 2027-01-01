#include "types.h"
#include "memlayout.h"
#include "course_sid.h"
#include "lab1.h"
#include "lab2.h"
#include "riscv.h"
#include "proc.h"
#include "spinlock.h"

#define UART_THR 0
#define UART_RHR 0
#define UART_IER 1
#define UART_FCR 2
#define UART_LCR 3
#define UART_LSR 5
#define UART_LSR_RX_READY (1 << 0)
#define UART_LSR_THRE (1 << 5)
#define THROTTLE_PERIOD (16 + (COURSE_SID % 16))

static unsigned int sent_since_throttle;

static struct {
  struct spinlock lock;
  char buf[LAB2_BUF_SIZE];
  uint64 read;
  uint64 committed;
  uint64 edit;
  int dropping;
} input;

void
uartinit(void) //配置 UART，并允许接收中断
{
  initlock(&input.lock, "console");
  volatile unsigned char *uart = (volatile unsigned char *)UART0;
  uart[UART_IER] = 0;
  uart[UART_LCR] = 0x80;
  uart[0] = 0x03;
  uart[1] = 0x00;
  uart[UART_LCR] = 0x03;
  uart[UART_FCR] = 0x07;
  uart[UART_IER] = 0x01;
}

void
uartputc_sync(char c)
{
  volatile unsigned char *uart = (volatile unsigned char *)UART0;
  while ((uart[UART_LSR] & UART_LSR_THRE) == 0) //发送保持寄存器是不是空的
    ;
  uart[UART_THR] = (unsigned char)c;//把字符 c 写进 UART 的发送寄存器

  if (++sent_since_throttle == THROTTLE_PERIOD) { //节流
    sent_since_throttle = 0;
    for (volatile unsigned int i = 0; i < 128; ++i)
      asm volatile("nop");
  }
}

void
console_putc(char c)
{
  uartputc_sync(c);
#if LAB1_BANNER_PROTOCOL == 1 //逻辑字符后发送一个点
  uartputc_sync('.');
#endif
}

int
console_write(const char *src, int n)
{
  for (int i = 0; i < n; i++)
    uartputc_sync(src[i]);
  return n;
}

static void
consoleintr(int c)
{
  /*
   * 第1段·站6：UART 收到一个按键后进入这里。
   * 普通字符进入编辑区并通过 uartputc_sync 回显；换行提交整行并唤醒读者。
   */
  /* 输入环的 read/committed/edit 三个游标统一由 input.lock 保护。 */
  acquire(&input.lock);

  /* 把串口回车统一转换为 shell 使用的换行。 */
  if (c == '\r')
    c = '\n';

  /* 退格只能删除尚未提交给读取进程的编辑区字符。 */
  if (c == '\b' || c == 0x7f) {
    if (input.edit != input.committed) {
      input.edit--;
      uartputc_sync('\b');
      uartputc_sync(' ');
      uartputc_sync('\b');
    }
    release(&input.lock);
    return;
  }

  /* 换行表示当前编辑行完成，可以提交给 console_read。 */
  if (c == '\n') {
    /* 环中仍有空间时把行尾换行也保存进去。 */
    if (input.edit - input.read < LAB2_BUF_SIZE)
      input.buf[input.edit++ % LAB2_BUF_SIZE] = '\n';

    /* committed 推到 edit，console_read 从此可以看到整行数据。 */
    input.committed = input.edit;
    input.dropping = 0;

    /* 第1段·站6：把换行发送回终端；普通字符在函数末尾同样回显。 */
    uartputc_sync('\n');

    /* 第1段·站7：叫醒所有睡在 &input.read 频道的 console_read。 */
    wakeup(&input.read);
    release(&input.lock);
    return;
  }

  /* 行缓冲必须给结尾的 '\n' 预留一个槽位。 */
  if (input.edit - input.read < LAB2_BUF_SIZE - 1) {
    input.buf[input.edit++ % LAB2_BUF_SIZE] = c;
  } else {
    input.dropping = 1;
  }
  /*
   * 第1段·站6“键盘回显”：把刚收到的字符重新发到 UART 发送端，
   * 所以用户能在终端看到自己刚敲下的字符。
   */
  uartputc_sync(c);
  release(&input.lock);
}

void
uartintr(void)
{
  /* 第1段·站6入口：读尽 UART 接收寄存器中的按键，逐个交给 consoleintr。 */
  volatile unsigned char *uart = (volatile unsigned char *)UART0;
  while (uart[UART_LSR] & UART_LSR_RX_READY)
    consoleintr(uart[UART_RHR]);
}

int
console_read(char *dst, int n)
{
  /*
   * 第1段·站5：控制台读取。
   * 已提交输入为空时，Shell 睡在 &input.read 频道等待 consoleintr。
   */
  /* 非正长度不需要触碰输入环。 */
  if (n <= 0)
    return 0;

  /* 读取游标和“环是否为空”的条件都受 input.lock 保护。 */
  acquire(&input.lock);
  int copied = 0;

  while (copied < n) {
    /* read==committed 表示当前没有已经提交、可供读取的字符。 */
    while (input.read == input.committed) {
      /* 被 kill 时退出阻塞读，让 usertrap 处理进程终止。 */
      if (myproc()->killed) {
        release(&input.lock);
        return -1;
      }

      /*
       * 第1段·站5：原子释放 input.lock 并睡在 &input.read。
       * consoleintr 提交一行后会在同一频道 wakeup，因此不会漏掉输入。
       */
      sleep(&input.read, &input.lock); //proc.c
    }

    /* 第1段·站7：醒来后从已提交输入中取字符，逐层返回 sys_read/用户 gets。 */
    char c = input.buf[input.read++ % LAB2_BUF_SIZE];
    dst[copied++] = c;

    /* 行缓冲语义：读到换行就完成本次 read。 */
    if (c == '\n')
      break;
  }

  release(&input.lock);
  return copied;
}
