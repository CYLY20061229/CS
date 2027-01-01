#include "kernel/types.h"
#include "user/user.h"

#define BUDGET_PAGES 190

static int
test_pair(void)
{
  char *page = sbrk(4096);
  if (page == SBRK_ERROR)
    return -1;
  page[0] = 1;
  int pid = fork();
  if (pid == 0) {
    page[0] = 2;
    exit(page[0] == 2 ? 0 : 1);
  }
  int st = -1;
  wait(&st);
  if (st != 0 || page[0] != 1)
    return -1;
  page[0] = 3;
  return page[0] == 3 ? 0 : -1;
}

static int
test_children(void)
{
  char *page = sbrk(4096);
  if (page == SBRK_ERROR)
    return -1;
  page[0] = 7;
  for (int i = 0; i < 3; i++) {
    int pid = fork();
    if (pid == 0) {
      page[0] = 20 + i;
      exit(page[0] == 20 + i ? 0 : 1);
    }
    if (pid < 0)
      return -1;
  }
  for (int i = 0; i < 3; i++) {
    int st = -1;
    if (wait(&st) < 0 || st != 0)
      return -1;
  }
  return page[0] == 7 && pmc(1) == 0 ? 0 : -1;
}

static int
test_readonly_kill(void)
{
  int pid = fork();
  if (pid == 0) {
    *(volatile int *)0 = 1;
    exit(0);
  }
  int st = 0;
  return wait(&st) >= 0 && st != 0 ? 0 : -1;
}

static int
test_budget(void)
{
  char *pages = sbrk(BUDGET_PAGES * 4096);
  if (pages == SBRK_ERROR)
    return -1;
  for (int i = 0; i < BUDGET_PAGES; i++)
    pages[i * 4096] = 1;
  int pid = fork();
  if (pid == 0) {
    for (int i = 0; i < BUDGET_PAGES; i++)
      pages[i * 4096] = 2;
    exit(0);
  }
  int st = -1;
  return wait(&st) >= 0 && st == 0 ? 0 : -1;
}

static int
test_exec(void)
{
  int pid = fork();
  if (pid == 0) {
    char *argv[] = { "echo", "cowtest", 0 };
    exec("echo", argv);
    exit(1);
  }
  int st = -1;
  return wait(&st) >= 0 && st == 0 ? 0 : -1;
}

static int
test_bad_exec(void)
{
  return exec("echo", (char **)1) < 0 ? 0 : -1;
}

int
main(void)
{
  if (test_pair() < 0 || test_children() < 0 ||
      test_readonly_kill() < 0 || test_budget() < 0 ||
      test_exec() < 0 || test_bad_exec() < 0) {
    printf("COWTEST FAIL\n");
    exit(1);
  }
  printf("COWTEST PASS\n");
  exit(0);
}
