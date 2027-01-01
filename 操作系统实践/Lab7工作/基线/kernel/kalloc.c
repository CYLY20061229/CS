#include "types.h"
#include "riscv.h"
#include "memlayout.h"
#include "course_sid.h"
#include "spinlock.h"

extern char kernel_end[];
void printf(const char *, ...);

#define TOTAL_PAGES ((PHYSTOP - KERNBASE) / PGSIZE)

static struct {
  struct spinlock lock;
  uchar allocated[TOTAL_PAGES];
  uint16 refcnt[TOTAL_PAGES];
  uint64 cow_copies;
} kmem;

static uint64 first_page;
static int page_count;
static int highest_free;

static void __attribute__((noreturn))
kalloc_panic(const char *why)
{
  intr_off();
  printf("panic: %s\n", why);
  for (;;)
    asm volatile("wfi");
}

static int
page_index(uint64 pa)
{
  if (pa % PGSIZE || pa < first_page ||
      pa >= first_page + (uint64)page_count * PGSIZE)
    return -1;
  return (pa - first_page) / PGSIZE;
}

static int
ref_index(uint64 pa)
{
  if (pa % PGSIZE || pa < KERNBASE || pa >= PHYSTOP)
    return -1;
  return (pa - KERNBASE) / PGSIZE;
}

void
kinit(void)
{
  initlock(&kmem.lock, "kmem");
  first_page = PGROUNDUP((uint64)kernel_end);
  page_count = (PHYSTOP - first_page) / PGSIZE;
  if (page_count <= LAB3_MEMCAP_DELTA)
    page_count = 0;
  else
    page_count -= LAB3_MEMCAP_DELTA;
  highest_free = page_count - 1;
  kmem.cow_copies = 0;
  for (int i = 0; i < TOTAL_PAGES; i++) {
    kmem.allocated[i] = 0;
    kmem.refcnt[i] = 0;
  }
}

void *
kalloc(void)
{
  int index = -1;

  acquire(&kmem.lock);
#if LAB3_ALLOC_ORDER == 0
  for (int i = 0; i < page_count; i++)
    if (!kmem.allocated[i]) {
      index = i;
      break;
    }
#elif LAB3_ALLOC_ORDER == 1
  for (int i = highest_free; i >= 0; i--)
    if (!kmem.allocated[i]) {
      index = i;
      break;
    }
#else
  int middle = page_count / 2;
  for (int distance = 0; distance < page_count; distance++) {
    int i = (distance & 1) ? middle - (distance + 1) / 2
                           : middle + distance / 2;
    if (i >= 0 && i < page_count && !kmem.allocated[i]) {
      index = i;
      break;
    }
  }
#endif

  if (index < 0) {
    release(&kmem.lock);
    return 0;
  }
  kmem.allocated[index] = 1;
  uint64 pa = first_page + (uint64)index * PGSIZE;
  kmem.refcnt[ref_index(pa)] = 1;
#if LAB3_ALLOC_ORDER == 1
  while (highest_free >= 0 && kmem.allocated[highest_free])
    highest_free--;
#endif
  release(&kmem.lock);

  uchar *page = (uchar *)pa;
  for (uint64 i = 0; i < PGSIZE; i++)
    page[i] = 5;
  return page;
}

void
kfree(void *pa)
{
  int index = page_index((uint64)pa);
  int ridx = ref_index((uint64)pa);
  if (index < 0)
    return;

  acquire(&kmem.lock);
  if (!kmem.allocated[index] || kmem.refcnt[ridx] < 1)
    kalloc_panic("kfree: refcnt underflow");

  kmem.refcnt[ridx]--;
  if (kmem.refcnt[ridx] > 0) {
    release(&kmem.lock);
    return;
  }

  /* Poison only after the final reference disappears. */
  for (uint64 i = 0; i < PGSIZE; i++)
    ((uchar *)pa)[i] = 0x5a;
  kmem.allocated[index] = 0;
#if LAB3_ALLOC_ORDER == 1
  if (index > highest_free)
    highest_free = index;
#endif
  release(&kmem.lock);
}

void
kref_inc(uint64 pa)
{
  int index = page_index(pa);
  int ridx = ref_index(pa);
  if (index < 0 || ridx < 0)
    kalloc_panic("kref_inc: bad address");
  acquire(&kmem.lock);
  if (!kmem.allocated[index] || kmem.refcnt[ridx] < 1 ||
      kmem.refcnt[ridx] == (uint16)-1)
    kalloc_panic("kref_inc: bad refcnt");
  kmem.refcnt[ridx]++;
  release(&kmem.lock);
}

uint16
kref_get(uint64 pa)
{
  int ridx = ref_index(pa);
  if (page_index(pa) < 0 || ridx < 0)
    return 0;
  acquire(&kmem.lock);
  uint16 value = kmem.refcnt[ridx];
  release(&kmem.lock);
  return value;
}

uint64
kshared_count(void)
{
  uint64 count = 0;
  acquire(&kmem.lock);
  for (int i = 0; i < TOTAL_PAGES; i++)
    if (kmem.refcnt[i] > 1)
      count++;
  release(&kmem.lock);
  return count;
}

uint64
kcow_copy_count(void)
{
  acquire(&kmem.lock);
  uint64 count = kmem.cow_copies;
  release(&kmem.lock);
  return count;
}

void
kcow_record_copy(void)
{
  acquire(&kmem.lock);
  kmem.cow_copies++;
  release(&kmem.lock);
}

static int
kfree_count(void)
{
  int count = 0;
  acquire(&kmem.lock);
  for (int i = 0; i < page_count; i++)
    if (!kmem.allocated[i])
      count++;
  release(&kmem.lock);
  return count;
}

void
kref_selftest(void)
{
  int free0 = kfree_count();
  uchar *p = kalloc();
  if (!p || kref_get((uint64)p) != 1)
    kalloc_panic("kref selftest alloc");
  p[0] = 0xa5;
  kref_inc((uint64)p);
  kref_inc((uint64)p);
  if (kref_get((uint64)p) != 3 || kshared_count() != 1)
    kalloc_panic("kref selftest share");
  kfree(p);
  if (kref_get((uint64)p) != 2 || p[0] != 0xa5)
    kalloc_panic("kref selftest release2");
  kfree(p);
  if (kref_get((uint64)p) != 1 || p[0] != 0xa5)
    kalloc_panic("kref selftest release1");
  kfree(p);
  if (kfree_count() != free0 || kshared_count() != 0)
    kalloc_panic("kref selftest final");
  printf("kref selftest PASS\n");
}
