#include "defs.h"
#include "buf.h"
#include "param.h"
#include "course_sid.h"

#if LAB6_REPLACE_POLICY != 0
#error "This lab uses the student's assigned LRU policy (0)"
#endif

static struct {
  struct spinlock lock;
  uint64 clock;
  struct buf slots[LAB6_BUF_SLOTS];
} cache;

#ifdef LAB6_SELFTEST
static uint disk_reads;
static uint evictions_written;
#endif

void
binit(void)
{
  initlock(&cache.lock, "bcache");
  for (int i = 0; i < LAB6_BUF_SLOTS; i++)
    initsleeplock(&cache.slots[i].lock, "buffer");
}

static struct buf *
bget(uint dev, uint blockno)
{
  for (;;) {
    acquire(&cache.lock);
    struct buf *victim = 0;
    for (int i = 0; i < LAB6_BUF_SLOTS; i++) {
      struct buf *b = &cache.slots[i];
      if (b->last_use && b->dev == dev && b->blockno == blockno) {
        b->refcnt++;
        b->last_use = ++cache.clock;
        release(&cache.lock);
        acquiresleep(&b->lock);
        return b;
      }
      if (b->refcnt == 0 && (!victim || b->last_use < victim->last_use))
        victim = b;
    }

    if (!victim)
      panic("bget: no buffers");
    victim->refcnt = 1;
    if (victim->valid && victim->dirty) {
      // Keep the old identity visible and reserved while the disk sleeps.
      release(&cache.lock);
      acquiresleep(&victim->lock);
      if (victim->dirty) {
        bwrite(victim);
#ifdef LAB6_SELFTEST
        evictions_written++;
#endif
      }
      brelse(victim);
      // A concurrent caller may have assigned the requested block meanwhile.
      continue;
    }

    victim->dev = dev;
    victim->blockno = blockno;
    victim->valid = 0;
    victim->dirty = 0;
    victim->last_use = ++cache.clock;
    release(&cache.lock);
    acquiresleep(&victim->lock);
    return victim;
  }
}

struct buf *
bread(uint dev, uint blockno)
{
  struct buf *b = bget(dev, blockno);
  if (!b->valid) {
    virtio_disk_rw(b, 0);
    b->valid = 1;
#ifdef LAB6_SELFTEST
    disk_reads++;
#endif
  }
  return b;
}

void
bwrite(struct buf *b)
{
  if (!holdingsleep(&b->lock))
    panic("bwrite");
  virtio_disk_rw(b, 1);
  b->dirty = 0;
}

void
brelse(struct buf *b)
{
  if (!holdingsleep(&b->lock))
    panic("brelse");
  releasesleep(&b->lock);
  bunpin(b);
}

void
bpin(struct buf *b)
{
  acquire(&cache.lock);
  b->refcnt++;
  release(&cache.lock);
}

void
bunpin(struct buf *b)
{
  acquire(&cache.lock);
  if (b->refcnt == 0)
    panic("bunpin");
  b->refcnt--;
  release(&cache.lock);
}

#ifdef LAB6_SELFTEST
void
bio_selftest(void)
{
  // Use only bitmap-confirmed free blocks, and undo the data-byte change.
  struct buf *b = bread(ROOTDEV, 1);
  struct superblock sb;
  memmove(&sb, b->data, sizeof(sb));
  brelse(b);
  uint base = sb.size - LAB6_BUF_SLOTS - 1;
  if (sb.magic != FSMAGIC || sb.size != FSSIZE || base / BPB != (sb.size - 1) / BPB)
    panic("bio selftest: bad superblock");
  b = bread(ROOTDEV, BBLOCK(base, sb));
  for (uint i = base; i < sb.size; i++)
    if (b->data[(i % BPB) / 8] & (1U << (i % 8)))
      panic("bio selftest: scratch in use");
  brelse(b);

  uint reads = disk_reads;
  brelse(bread(ROOTDEV, base));
  brelse(bread(ROOTDEV, base));
  if (disk_reads - reads != 1)
    panic("bio selftest: cache hit");

  for (uint i = 1; i < LAB6_BUF_SLOTS; i++)
    brelse(bread(ROOTDEV, base + i));
  // A hit refreshes the oldest slot. The second-oldest, marked dirty, must go.
  brelse(bread(ROOTDEV, base));
  b = bread(ROOTDEV, base + 1);
  uchar original = b->data[0];
  b->data[0] ^= 0x5a;
  b->dirty = 1;
  brelse(b);
  for (uint i = 2; i < LAB6_BUF_SLOTS; i++)
    brelse(bread(ROOTDEV, base + i));
  brelse(bread(ROOTDEV, base));

  uint writes = evictions_written;
  brelse(bread(ROOTDEV, base + LAB6_BUF_SLOTS));
  if (evictions_written - writes != 1)
    panic("bio selftest: dirty LRU victim");
  reads = disk_reads;
  b = bread(ROOTDEV, base + 1);
  if (disk_reads - reads != 1 || b->data[0] != (uchar)(original ^ 0x5a))
    panic("bio selftest: dirty data");
  b->data[0] = original;
  bwrite(b);
  brelse(b);
  printf("BIO PASS: hit, dirty writeback, LRU victim\n");
}
#endif
