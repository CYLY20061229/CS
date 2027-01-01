#include "kernel/types.h"
#include "user/user.h"

int
main(void)
{
  unsigned long long c0 = pmc(0);
  int pid = fork();
  if (pid == 0) {
    char *argv[2];
    argv[0] = "hi";
    argv[1] = 0;
    exec("hi", argv);
    printf("T5-1 FAIL: exec hi\n");
    exit(1);
  }
  wait(0);
  unsigned long long c1 = pmc(0);
  printf("T5-1 copies: %llu -> %llu (delta %llu)\n", c0, c1, c1 - c0);
  if (c1 - c0 <= 2) {
    printf("T5-1 PASS: fork-immediately-exec ~zero copy\n");
    exit(0);
  }
  printf("T5-1 FAIL: excessive copies\n");
  exit(1);
}
