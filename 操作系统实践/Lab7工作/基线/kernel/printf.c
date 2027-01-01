#include <stdarg.h>
#include "types.h"
#include "lab1.h"

static void
print_uint(uint64 value, unsigned int base)
{
  char digits[sizeof(uint64) * 8];
  unsigned int count = 0;
  const char symbols[] = "0123456789abcdef";

  do {
    digits[count++] = symbols[value % base];
    value /= base;
  } while (value != 0);

  while (count != 0)
    console_putc(digits[--count]);
}

static void
print_string(const char *s)
{
  if (s == 0)
    s = "(null)";
  while (*s != '\0')
    console_putc(*s++);
}
//在这里
void
printf(const char *format, ...)
{
  va_list args;
  va_start(args, format);
  for (const char *p = format; *p != '\0'; ++p) {
    if (*p != '%') {
      console_putc(*p);
      continue;
    }

    ++p;
    if (*p == '\0') {
      console_putc('%');
      break;
    }

    switch (*p) {
    case 'd': {
      int value = va_arg(args, int);
      if (value < 0) {
        console_putc('-');
        print_uint((uint64)(-(long)value), 10);
      } else {
        print_uint((uint64)value, 10);
      }
      break;
    }
    case 'u':
      print_uint(va_arg(args, unsigned int), 10);
      break;
    case 'x':
      print_uint(va_arg(args, unsigned int), 16);
      break;
    case 'l':
      if (p[1] == 'u') {
        ++p;
        print_uint(va_arg(args, uint64), 10);
      } else if (p[1] == 'x') {
        ++p;
        print_uint(va_arg(args, uint64), 16);
      } else {
        console_putc('%');
        console_putc('l');
      }
      break;
    case 's':
      print_string(va_arg(args, const char *));
      break;
    case 'c':
      console_putc((char)va_arg(args, int));
      break;
    case '%':
      console_putc('%');
      break;
    default:
      console_putc('%');
      console_putc(*p);
      break;
    }
  }
  va_end(args);
}
