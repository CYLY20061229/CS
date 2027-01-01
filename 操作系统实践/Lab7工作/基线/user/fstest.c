#include "kernel/types.h"
#include "kernel/stat.h"
#include "kernel/fcntl.h"
#include "user/user.h"

static void
check(int ok, const char *where)
{
  if (!ok) {
    printf("fstest FAIL: %s\n", where);
    exit(1);
  }
}

static void
links(void)
{
  const char message[] = "persistent";
  char buf[sizeof(message)];
  struct stat st;
  unlink("fst-original");
  unlink("fst-link");
  int fd = open("fst-original", O_CREATE | O_RDWR | O_TRUNC);
  check(fd >= 0, "create");
  check(write(fd, message, sizeof(message)) == sizeof(message), "write");
  check(fstat(fd, &st) == 0 && st.size == sizeof(message) && st.nlink == 1, "fstat");
  check(close(fd) == 0 && link("fst-original", "fst-link") == 0, "create hard link");
  fd = open("fst-link", O_RDWR);
  check(fd >= 0 && fstat(fd, &st) == 0 && st.nlink == 2, "two hard links");
  check(unlink("fst-original") == 0 && unlink("fst-link") == 0, "unlink both names");
  check(open("fst-link", O_RDONLY) < 0 && fstat(fd, &st) == 0 && st.nlink == 0, "unlinked inode");
  check(read(fd, buf, sizeof(buf)) == sizeof(buf) && !memcmp(buf, message, sizeof(buf)), "read after unlink");
  check(write(fd, "!", 1) == 1 && fstat(fd, &st) == 0 && st.size == sizeof(message) + 1, "write after unlink");
  check(close(fd) == 0, "last close");
}

static void
large_file(void)
{
  static char expected[1024], actual[1024];
  for (int pass = 0; pass < 2; pass++) {
    int fd = open("fst-large", O_CREATE | O_RDWR | O_TRUNC);
    check(fd >= 0, "large create");
    for (int block = 0; block < 16; block++) {
      for (int i = 0; i < sizeof(expected); i++)
        expected[i] = i * 7 + block * 19 + pass;
      check(write(fd, expected, sizeof(expected)) == sizeof(expected), "large write");
    }
    check(close(fd) == 0, "large close");
    fd = open("fst-large", O_RDONLY);
    check(fd >= 0, "large reopen");
    for (int block = 0; block < 16; block++) {
      for (int i = 0; i < sizeof(expected); i++)
        expected[i] = i * 7 + block * 19 + pass;
      check(read(fd, actual, sizeof(actual)) == sizeof(actual) &&
            !memcmp(actual, expected, sizeof(actual)), "large verify");
    }
    check(read(fd, actual, 1) == 0 && close(fd) == 0, "large EOF");
    check(unlink("fst-large") == 0, "large unlink");
  }
}

static void
directories(void)
{
  check(mkdir("fst-dir") == 0 && mkdir("fst-dir/sub") == 0, "nested mkdir");
  check(unlink("fst-dir") < 0 && chdir("fst-dir/sub") == 0, "nonempty and chdir");
  int fd = open("../leaf", O_CREATE | O_RDWR);
  check(fd >= 0 && close(fd) == 0, "relative parent path");
  fd = open("/fst-dir/leaf", O_RDONLY);
  check(fd >= 0 && close(fd) == 0, "absolute path");
  check(unlink(".") < 0 && unlink("..") < 0, "dot entries");
  check(unlink("../leaf") == 0 && chdir("/") == 0, "return to root");
  check(unlink("fst-dir/sub") == 0 && unlink("fst-dir") == 0, "remove empty dirs");
}

int
main(void)
{
  links();
  large_file();
  directories();
  printf("FSTEST PASS: fstat, delayed unlink, indirect blocks, nested paths\n");
  return 0;
}
