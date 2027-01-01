# swtch(old, new)：切换两个内核执行流。
#
# RISC-V 调用约定把 old、new 分别放在 a0、a1。这里保存 14 个
# callee-saved 寄存器（ra、sp、s0-s11）到 old，再从 new 恢复。
# 最后的 ret 使用刚恢复的 ra，因此并不是回到当前调用者，而是落到
# new 所代表的执行流：旧进程会回到 sched()，新进程首次运行会到 forkret()。
.globl swtch
swtch:
        # 保存当前执行流的返回地址、栈顶和被调用者保存寄存器。
        sd ra, 0(a0)
        sd sp, 8(a0)
        sd s0, 16(a0)
        sd s1, 24(a0)
        sd s2, 32(a0)
        sd s3, 40(a0)
        sd s4, 48(a0)
        sd s5, 56(a0)
        sd s6, 64(a0)
        sd s7, 72(a0)
        sd s8, 80(a0)
        sd s9, 88(a0)
        sd s10, 96(a0)
        sd s11, 104(a0)

        # 装入目标执行流的同一组寄存器。
        ld ra, 0(a1)
        ld sp, 8(a1)
        ld s0, 16(a1)
        ld s1, 24(a1)
        ld s2, 32(a1)
        ld s3, 40(a1)
        ld s4, 48(a1)
        ld s5, 56(a1)
        ld s6, 64(a1)
        ld s7, 72(a1)
        ld s8, 80(a1)
        ld s9, 88(a1)
        ld s10, 96(a1)
        ld s11, 104(a1)
        # 跳转到 new->ra，至此已经处于另一个内核执行流。
        ret
