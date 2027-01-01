#include "types.h"
#include "course_sid.h"
#include "riscv.h"

extern void main(void);
extern void supervisor_trap(void);

void __attribute__((noreturn))
start(void)
{
  uint64 status = r_mstatus();
  status &= ~(MSTATUS_MPP_MASK | (1L << 3)); // MPP=0, MIE=0.清除返回特权位和中断位
  status |= MSTATUS_MPP_S; //MPP=S,设置返回特权位为S
  w_mstatus(status);
  w_mie(0);

  w_mepc((uint64)main);//设置返回地址为main函数的地址
  w_medeleg(0xffff); //所有异常都委托给S态处理
  w_mideleg(0xffff); //所有中断都委托给S态处理
  w_stvec((uint64)supervisor_trap); //设置S态异常处理函数的入口地址
  w_sie(r_sie() | SIE_SEIE | SIE_STIE);
  w_satp(0); // Bare: physical addresses are used directly.
  asm volatile("sfence.vma" ::: "memory"); //清除可能失效的地址转换缓存

  // S-mode instruction fetches and UART MMIO need physical access.
  w_pmpaddr0(0x3fffffffffffffull);
  w_pmpcfg0(0x0f);//让S态可以访问所有物理地址

  // 允许 S 态读取 time 并使用 stimecmp，启动第一次时钟中断。
  w_menvcfg(r_menvcfg() | MENVCFG_STCE);
  w_mcounteren(r_mcounteren() | 2);
  w_stimecmp(r_time() + (uint64)LAB2_TICK * 100000);
  w_tp(r_mhartid());

  asm volatile("mret" ::: "memory");//切到 S 态
  __builtin_unreachable();
}
