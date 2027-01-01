#include "kernel/types.h"
#include "user/user.h"

int
main(void)
{
  char *page = sbrk(4096);
  if (page == (char *)-1) {
    printf("T5-2 FAIL: sbrk\n");
    exit(1);
  }
  for (int i = 0; i < 4096; i++)
    page[i] = 0x11;

  unsigned long long c0 = pmc(0);
  int pid = fork();
  if (pid == 0) {
    if (pmc(1) == 0)
      printf("T5-2 WARN: shared count is zero\n");
    for (int i = 0; i < 4096; i++)
      page[i] = 0x22;
    for (int i = 0; i < 4096; i++)
      if (page[i] != 0x22) {
        printf("T5-2 FAIL: child read-back\n");
        exit(1);
      }
    exit(0);
  }
  for (int i = 0; i < 4096; i++)
    page[i] = 0x33;
  for (int i = 0; i < 4096; i++)
    if (page[i] != 0x33) {
      printf("T5-2 FAIL: parent read-back\n");
      exit(1);
    }
  int st;
  wait(&st);
  unsigned long long c1 = pmc(0);
  printf("T5-2 copies delta = %llu (expect 2)\n", c1 - c0);
  if (st == 0 && c1 - c0 == 2) {
    printf("T5-2 PASS: pair-write exact 2 copies, data isolated\n");
    exit(0);
  }
  printf("T5-2 FAIL\n");
  exit(1);
}
