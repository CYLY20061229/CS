#include "kernel/types.h"
#include "user/user.h"

int
main(int argc, char *argv[])
{
  if (argc < 1 || argv == 0) {
    printf("T5-3 FAIL: invalid argc=%d argv=%p\n", argc, argv);
    exit(1);
  }
  if (((unsigned long)argv & 0xfUL) != 0) {
    printf("T5-3 FAIL: argv=%p not 16-byte aligned\n", argv);
    exit(1);
  }
  if (argv[argc] != 0) {
    printf("T5-3 FAIL: argv[%d]=%p (expect NULL sentinel)\n", argc, argv[argc]);
    exit(1);
  }
  for (int i = 0; i < argc; i++)
    if (argv[i] == 0 || argv[i][0] == '\0') {
      printf("T5-3 FAIL: argv[%d] is empty\n", i);
      exit(1);
    }
  for (int i = 1; i < argc; i++) {
    write(1, argv[i], strlen(argv[i]));
    write(1, i + 1 < argc ? " " : "\n", 1);
  }
  if (argc == 1)
    write(1, "\n", 1);
  printf("T5-3 PASS: argc=%d argv[0]=%s aligned\n", argc, argv[0]);
  exit(0);
}
