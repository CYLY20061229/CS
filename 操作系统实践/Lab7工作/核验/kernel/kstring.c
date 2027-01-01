#include "defs.h"

void *
memset(void *dst, int value, uint64 n)
{
  uchar *bytes = dst;
  for (uint64 i = 0; i < n; i++)
    bytes[i] = value;
  return dst;
}

void *
memmove(void *dst, const void *src, uint64 n)
{
  uchar *to = dst;
  const uchar *from = src;
  if ((uint64)to > (uint64)from && (uint64)to - (uint64)from < n) {
    while (n > 0) {
      n--;
      to[n] = from[n];
    }
  } else {
    for (uint64 i = 0; i < n; i++)
      to[i] = from[i];
  }
  return dst;
}
