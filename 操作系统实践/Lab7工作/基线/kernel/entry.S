#include "course_sid.h"

  .section .text
  .globl _entry
  .balign 4
_entry:
  csrci mstatus, 8
  csrw mie, zero
  csrr a0, mhartid
  bnez a0, park

  la sp, boot_stack_top
  la t0, machine_trap
  csrw mtvec, t0
  call start

park:
  wfi
  j park

  .globl machine_trap
  .balign 4
machine_trap:
  wfi
  j machine_trap

  .globl supervisor_trap
  .balign 4
supervisor_trap:
  wfi
  j supervisor_trap

  .section .bss
  .balign 16
boot_stack:
  .space LAB1_STACK_KB * 1024
  .globl boot_stack_top
boot_stack_top:
