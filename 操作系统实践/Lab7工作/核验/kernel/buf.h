#ifndef KERNEL_BUF_H
#define KERNEL_BUF_H

#include "types.h"
#include "fs.h"
#include "sleeplock.h"

struct buf {
  int valid;
  int disk;
  int dirty;
  uint dev;
  uint blockno;
  uint refcnt;
  uint64 last_use;  // 0 means this slot has never been assigned.
  struct sleeplock lock;
  uchar data[BSIZE];
};

#endif
