#include "types.h"
#include "memlayout.h"

void
plicinit(void) //UART 负责收发字符，PLIC 负责把 UART 外部中断转发给 CPU。UART 中断不是直接调用 C 函数，而是先经过 CPU Trap，再由内核查询 PLIC，确认中断来源是 UART。
{
  *(volatile uint32 *)(PLIC_PRIORITY + UART0_IRQ * 4) = 1;
  *(volatile uint32 *)(PLIC_PRIORITY + VIRTIO0_IRQ * 4) = 1;
  *(volatile uint32 *)PLIC_SENABLE(0) = (1U << UART0_IRQ) | (1U << VIRTIO0_IRQ);
  *(volatile uint32 *)PLIC_SPRIORITY(0) = 0;
}

int
plic_claim(void)
{
  return *(volatile uint32 *)PLIC_SCLAIM(0);
}

void
plic_complete(int irq)
{
  *(volatile uint32 *)PLIC_SCLAIM(0) = irq;
}
