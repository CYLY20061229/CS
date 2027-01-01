#ifndef LAB2_H
#define LAB2_H

/* 学号 2024302111036 的 Lab2 个性化参数。 */
#define LAB2_TICK          2
#define LAB2_BUF_SEMANTICS 0
#define LAB2_BUF_SIZE      32

/*
 * Lab2 尚未启用页表。所有用户进程轮流使用同一个物理运行窗口，
 * 切换时由内核在运行窗口和各进程的备份区之间复制。
 */
#define LAB2_USER_PAGES       4
#define LAB2_USER_MEMORY_SIZE (LAB2_USER_PAGES * PGSIZE)
#define LAB2_KERNEL_STACK_SIZE PGSIZE

#endif
