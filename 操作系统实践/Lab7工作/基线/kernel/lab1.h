#ifndef LAB1_H
#define LAB1_H

void uartputc_sync(char c);
void console_putc(char c);
void uartinit(void);
void uartintr(void);
int console_read(char *dst, int n);
int console_write(const char *src, int n);
void printf(const char *format, ...);

#endif
