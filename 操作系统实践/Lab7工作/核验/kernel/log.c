#include "defs.h"
#include "buf.h"
#include "log_budget.h"

struct logheader {
  int n;
  int block[LAB6_LOG_BLOCKS];
};

static struct {
  struct spinlock lock;
  int dev;
  uint start;
  uint fs_size;
  int outstanding;
  int committing;
  struct logheader header;
} journal;

static void
crash_check(int stage)
{
  if (crash_should_fire(stage))
    crash_at(stage);
}

static void
write_head(void)
{
  struct buf *b = bread(journal.dev, journal.start);
  memmove(b->data, &journal.header, sizeof(journal.header));
  bwrite(b);
  brelse(b);
}

static void
install_trans(int recovering)
{
  for (int i = 0; i < journal.header.n; i++) {
    struct buf *from = bread(journal.dev, journal.start + 1 + i);
    struct buf *to = bread(journal.dev, journal.header.block[i]);
    memmove(to->data, from->data, BSIZE);
    bwrite(to);
    if (!recovering)
      bunpin(to);
    brelse(to);
    brelse(from);
    if (!recovering && i + 1 == (journal.header.n + 1) / 2)
      crash_check(CRASH_INSTALL_HALF);
  }
}

static void
recover_from_log(void)
{
  struct buf *b = bread(journal.dev, journal.start);
  memmove(&journal.header, b->data, sizeof(journal.header));
  brelse(b);

  int n = journal.header.n;
  if (n < 0 || n > LAB6_LOG_BLOCKS)
    panic("invalid log header");
  for (int i = 0; i < n; i++) {
    uint block = journal.header.block[i];
    if (block < journal.start + LAB6_LOG_BLOCKS + 1 || block >= journal.fs_size)
      panic("invalid log home block");
    for (int j = 0; j < i; j++)
      if (journal.header.block[j] == journal.header.block[i])
        panic("duplicate log home block");
  }
  printf("[wal] recovery header.n=%d\n", n);
  if (n > 0) {
    install_trans(1);
    journal.header.n = 0;
    write_head();
    printf("[wal] replayed %d blocks\n", n);
  }
}

void
initlog(int dev, struct superblock *sb)
{
  if (sb->nlog != LAB6_LOG_BLOCKS + 1 || sb->logstart != 2 ||
      sb->size != FSSIZE || sb->logstart + sb->nlog != sb->inodestart)
    panic("invalid log layout");
  initlock(&journal.lock, "log");
  journal.dev = dev;
  journal.start = sb->logstart;
  journal.fs_size = sb->size;
  recover_from_log();
}

void
begin_op(void)
{
  acquire(&journal.lock);
  while (journal.committing ||
         journal.header.n + (journal.outstanding + 1) * OP_MAX_BLOCKS > LOG_PIN_CAP)
    sleep(&journal, &journal.lock);
  journal.outstanding++;
  release(&journal.lock);
}

void
log_write(struct buf *b)
{
  if (!holdingsleep(&b->lock))
    panic("log_write unlocked buffer");
  acquire(&journal.lock);
  if (!journal.outstanding || journal.committing || b->dev != (uint)journal.dev)
    panic("log_write outside transaction");
  b->dirty = 1;
  for (int i = 0; i < journal.header.n; i++) {
    if (journal.header.block[i] == (int)b->blockno) {
      release(&journal.lock);
      return;
    }
  }
  if (journal.header.n >= LOG_PIN_CAP)
    panic("too big a transaction");
  journal.header.block[journal.header.n++] = b->blockno;
  bpin(b);
  release(&journal.lock);
}

static void
write_log(void)
{
  for (int i = 0; i < journal.header.n; i++) {
    struct buf *from = bread(journal.dev, journal.header.block[i]);
    struct buf *to = bread(journal.dev, journal.start + 1 + i);
    memmove(to->data, from->data, BSIZE);
    bwrite(to);
    brelse(to);
    brelse(from);
    if (i + 1 == (journal.header.n + 1) / 2)
      crash_check(CRASH_LOG_WRITING);
  }
}

static void
commit(void)
{
  if (journal.header.n == 0)
    return;
  write_log();
  crash_check(CRASH_LOG_WRITTEN);
  write_head();  // Durable nonzero header is the commit point.
  crash_check(CRASH_HEADER_DONE);
  install_trans(0);
  crash_check(CRASH_INSTALL_DONE);
  journal.header.n = 0;
  write_head();
}

void
end_op(void)
{
  acquire(&journal.lock);
  if (journal.committing || journal.outstanding < 1)
    panic("end_op");
  if (--journal.outstanding > 0) {
    wakeup(&journal);
    release(&journal.lock);
    return;
  }
  journal.committing = 1;
  release(&journal.lock);
  commit();
  acquire(&journal.lock);
  journal.committing = 0;
  wakeup(&journal);
  release(&journal.lock);
}

#ifdef LAB6_SELFTEST
void
log_selftest(void)
{
  extern struct superblock sb;
  uint scratch = sb.size - 1;
  struct buf *b = bread(ROOTDEV, BBLOCK(scratch, sb));
  if (b->data[(scratch % BPB) / 8] & (1U << (scratch % 8)))
    panic("log selftest: scratch in use");
  brelse(b);
  begin_op();
  b = bread(ROOTDEV, scratch);
  uchar old = b->data[0];
  for (int i = 1; i <= 5; i++) {
    b->data[0] = old ^ i;
    log_write(b);
    if (journal.header.n != 1)
      panic("log selftest: absorption");
  }
  brelse(b);
  end_op();
  begin_op();
  b = bread(ROOTDEV, scratch);
  virtio_disk_rw(b, 0); // Verify the home block rather than just its cache copy.
  if (b->data[0] != (uchar)(old ^ 5))
    panic("log selftest: persisted byte");
  b->data[0] = old;
  log_write(b);
  brelse(b);
  end_op();
  printf("WAL PASS: 5 writes absorbed into 1 block, final byte on disk\n");
}
#endif
