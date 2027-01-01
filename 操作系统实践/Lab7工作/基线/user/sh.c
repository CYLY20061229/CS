/* 预置支撑代码（请勿修改） —— 支持空格分词参数的最小 shell（lab5 升级版） */
#include "kernel/types.h"
#include "user/user.h"

#define MAXARGS 16

static int
parse_args(char *s, char *argv[], int max)
{
  int argc = 0;
  while (*s != '\0' && argc < max - 1) {
    while (*s == ' ' || *s == '\t' || *s == '\n' || *s == '\r')
      *s++ = '\0';
    if (*s == '\0')
      break;
    argv[argc++] = s;
    while (*s != '\0' && *s != ' ' && *s != '\t' &&
           *s != '\n' && *s != '\r')
      s++;
  }
  argv[argc] = 0;
  return argc;
}

int
main(void)
{
  static char buf[64];
  char *argv[MAXARGS];

  while (1) {
    printf("sh> ");
    gets(buf, sizeof(buf));
    if (buf[0] == '\0')
      continue;

    int argc = parse_args(buf, argv, MAXARGS);
    if (argc == 0)
      continue;

    int pid = fork();
    if (pid < 0) {
      printf("fork failed\n");
      continue;
    }
    if (pid == 0) {
      exec(argv[0], argv);
      printf("exec %s failed\n", argv[0]);
      exit(1);
    }
    wait(0);
  }
}
