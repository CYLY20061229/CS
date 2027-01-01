#include "types.h"
#include "riscv.h"
#include "memlayout.h"
#include "param.h"
#include "course_sid.h"
#include "proc.h"
#include "spinlock.h"

void *kalloc(void);
void kfree(void *);
void kref_inc(uint64);
uint16 kref_get(uint64);
void kcow_record_copy(void);
void proc_mapstacks(pagetable_t);
void printf(const char *, ...);
int console_write(const char *, int);

pagetable_t kernel_pagetable;
static struct spinlock cow_lock;

void
cowinit(void)
{
  initlock(&cow_lock, "cow");
}

extern char etext[];
extern char trampoline[];

static void
bytes_zero(void *dst, uint64 n)
{
  uchar *p = dst;
  while (n--)
    *p++ = 0;
}

static void
bytes_copy(void *dst, const void *src, uint64 n)
{
  uchar *d = dst;
  const uchar *s = src;
  while (n--)
    *d++ = *s++;
}
//walk() 根据虚拟地址的三级页号索引遍历 Sv39 页表，按需通过 kalloc() 创建缺失的中间页表，最终返回最低级页表项的指针；若地址无效、页表缺失且不允许分配，或分配失败，则返回 0，并在分配失败时回滚新建页表。
pte_t *
walk(pagetable_t pagetable, uint64 va, int alloc)
{
  if (va >= MAXVA)
    return 0;
  //   *
  //  * Sv39 有三级页表：
  //  *   L2 → L1 → L0
  //  *
  //  * 由于根页表 L2 已经由调用者提供，
  //  * 最多只需要新建 L1 和 L0 两张页表。
  //  *
  //  * made[]：
  //  *   保存本次新分配的页表地址。
  //  *
  //  * parents[]：
  //  *   保存指向这些新页表的父级 PTE 指针。
  //  *
  //  * nmade：
  //  *   记录已经新建的页表数量。
  //  *
  //  * 作用：
  //  *   如果后续 kalloc() 失败，可以撤销已经创建的页表，
  //  *   避免内存泄漏以及留下错误的页表映射。
  //  */
  pagetable_t made[2];
  pte_t *parents[2];
  int nmade = 0;
  //    从 L2 根页表向下遍历到 L0 页表。
  //  *
  //  * level = 2：处理 L2 页表中的 PTE
  //  * level = 1：处理 L1 页表中的 PTE
  for (int level = 2; level > 0; level--) {
    //  * 根据虚拟地址 va 中对应级别的 VPN，
    //  *    找到当前页表中的页表项。
    //  *
    //  * PX(level, va)：
    //  *   从 va 中提取对应层级的 9 位索引。
    //  *
    //  * 例如：
    //  *   level = 2 → 提取 VPN[2]
    //  *   level = 1 → 提取 VPN[1]
    //  *
    //  * pagetable[索引]：
    //  *   当前页表中的一个 PTE。
    //  *
    //  * &：
    //  *   取得该 PTE 的地址。
    //  *
    //  * 所以 pte 指向当前层级中需要检查的页表项。
    pte_t *pte = &pagetable[PX(level, va)];
    if (*pte & PTE_V) {

      /*
       * 检查当前 PTE 是否为叶子页表项。
       *
       * 在 RISC-V Sv39 中：
       *
       * PTE_R：可读
       * PTE_W：可写
       * PTE_X：可执行
       *
       * 如果 R/W/X 中至少有一位被设置，
       * 则该有效 PTE 表示叶子映射，而不是指向下一级页表。
       *
       * 此函数只支持沿着 L2 → L1 → L0
       * 查找最低级的 4KB 页映射。
       *
       * 因此，如果在 L2 或 L1 遇到叶子 PTE，
       * 就直接返回 0。
       *
       */
      if (*pte & (PTE_R | PTE_W | PTE_X))
        return 0;
      //   说明它是一个非叶子页表项，
      //  * 里面存储了下一层页表的物理页号。
      //  *
      //  * PTE2PA(*pte)：
      //  *   从 PTE 中提取物理页号，
      //  *   并转换为下一层页表的物理起始地址。
      //  *
      //  * 将 pagetable 更新为下一层页表地址，
      //  * 下一次循环就可以继续向下查找。
      //  *
      //  * 当前内核将 RAM 进行恒等映射，
      //  * 因此这里可以直接通过该地址访问页表。
      //
      pagetable = (pagetable_t)PTE2PA(*pte);
    } else {
      //当前 PTE 无效，说明下一层页表不存在。
      if (!alloc)
        return 0;
      //  * 申请一个新的 4KB 物理页，
      //  *    用来存放下一层页表。
      //  *
      //  * kalloc() 返回该物理页的起始地址。
      //  */

      pagetable_t child = (pagetable_t)kalloc();
      if (child == 0) {
          /*
         * nmade 记录本次新建了多少张页表。
         *
         * 按照创建的逆序进行回滚：
         *
         * ① nmade--：
         *    找到最后一张新建页表。
         *
         * ② *parents[nmade] = 0：
         *    清除父页表中指向它的 PTE，
         *    使这条页表连接失效。
         *
         * ③ kfree(made[nmade])：
         *    释放对应的物理页。
         *
         * 重复操作直到撤销所有本次创建的页表。
         *
         * 原来就存在的页表不会被释放。
         */
        while (nmade > 0) {
          nmade--;
          *parents[nmade] = 0;
          kfree(made[nmade]);
        }
        return 0;
      }
      bytes_zero(child, PGSIZE);//初始化新页表。

      parents[nmade] = pte;// 保存父页表项的地址。
      made[nmade++] = child;//保存新页表的地址 并将 nmade 加 1。
      *pte = PA2PTE(child) | PTE_V; // 建立父页表到新子页表的连接。将 child 的物理地址转换为 PTE 中的 PPN 编码。
      pagetable = child;
    }
  }
  return &pagetable[PX(0, va)];
}

static int
table_empty(pagetable_t table)
{
  for (int i = 0; i < 512; i++)
    if (table[i] & PTE_V)
      return 0;
  return 1;
}

static void
prune_empty_tables(pagetable_t table, int level)
{
  if (level == 0)
    return;
  for (int i = 0; i < 512; i++) {
    pte_t pte = table[i];
    if ((pte & PTE_V) && (pte & (PTE_R | PTE_W | PTE_X)) == 0) {
      pagetable_t child = (pagetable_t)PTE2PA(pte);
      prune_empty_tables(child, level - 1);
      if (table_empty(child)) {
        table[i] = 0;
        kfree(child);
      }
    }
  }
}

/*
 * mappages()：建立虚拟地址到物理地址的页表映射。
 *
 * 参数：
 *   pagetable：要修改的根页表
 *   va       ：虚拟地址起始位置
 *   size     ：需要映射的内存大小（字节）
 *   pa       ：物理地址起始位置
 *   perm     ：页表权限，例如 PTE_R、PTE_W、PTE_X、PTE_U
 * 主要流程：
 * 1. 检查映射参数是否合法
 * 2. 按 4KB 页面逐页建立 VA → PA 映射
 * 3. 为每页设置物理页号、权限和有效位
 * 4. 如果失败，撤销已经建立的映射并清理空页表
 *
 */

int
mappages(pagetable_t pagetable, uint64 va, uint64 size,
         uint64 pa, int perm)
{
  /*
   * 1. 检查参数是否合法。
   *
   * size == 0：
   *   不允许映射长度为 0 的区域。
   *
   * va % PGSIZE：
   *   检查虚拟地址是否按 4KB 对齐。
   *
   * size % PGSIZE：
   *   检查映射长度是否为 4KB 的整数倍。
   *
   * va + size < va：
   *   检查地址相加是否发生无符号整数溢出。
   *
   * 任一条件成立，直接返回 -1。
   */
  if (size == 0 || va % PGSIZE ||
      size % PGSIZE || va + size < va)
    return -1;

  /*
   * 2. 保存映射起始地址。
   *
   * start 用于映射失败后的回滚操作。
   */
  uint64 start = va;

  /*
   * mapped 表示已经成功映射的字节数。
   *
   * 初始为 0，每成功处理一个页面增加 PGSIZE。
   */
  uint64 mapped = 0;

  /*
   * 3. 按页建立映射。
   *
   * 每次循环处理一个 4KB 页面。
   *
   * 第一次：
   *   va → pa
   *
   * 第二次：
   *   va + 4096 → pa + 4096
   *
   * 依次类推，直到映射完整个 size 范围。
   */
  for (; mapped < size; mapped += PGSIZE) {

    /*
     * 4. 查找当前虚拟地址对应的 L0 页表项。
     *
     * walk() 根据三级页表逐级查找 PTE。
     *
     * 第三个参数 alloc = 1：
     *   如果中间页表不存在，
     *   允许调用 kalloc() 分配新的页表。
     *
     * 返回的是 PTE 的指针，而不是物理页地址。
     */
    pte_t *pte = walk(pagetable, va + mapped, 1);

    /*
     * 5. 检查是否可以建立映射。
     *
     * pte == 0：
     *   walk() 查找或创建页表失败。
     *
     * *pte & PTE_V：
     *   当前页表项已经有效，
     *   说明该虚拟页已经存在映射。
     *
     * 不允许直接覆盖已有映射，因此进入 fail。
     */
    if (pte == 0 || (*pte & PTE_V))
      goto fail;

    /*
     * 6. 填写页表项，建立 VA → PA 映射。
     *
     * PA2PTE(pa + mapped)：
     *   将当前物理页地址转换为 PTE 中的物理页号编码。
     *
     * perm：
     *   设置页表访问权限。
     *
     * PTE_V：
     *   将页表项标记为有效。
     *
     * 例如：
     *   VA 0x4000 → PA 0x80200000
     *   权限为 PTE_R | PTE_W | PTE_U
     *
     * 注意：
     *   这一步只是修改页表项，
     *   不会向物理页中复制数据。
     */
    *pte = PA2PTE(pa + mapped) | perm | PTE_V;
  }

  // 所有页面映射成功。
  return 0;

fail:
  /*
   * 7. 映射失败时，回滚之前成功建立的映射。
   *
   * mapped 表示此前成功映射的总字节数。
   *
   * 从 start 开始遍历，逐页撤销本次建立的映射。
   */
  for (uint64 off = 0; off < mapped; off += PGSIZE) {

    /*
     * 查找之前已经映射的虚拟页。
     *
     * alloc = 0：
     *   只查找，不允许创建新页表。
     */
    pte_t *pte = walk(pagetable, start + off, 0);

    /*
     * 将对应 PTE 清零。
     *
     * 清除物理页号、访问权限和有效位，
     * 使该虚拟地址不再映射到原物理页。
     *
     * 注意：
     *   这里只解除映射，并没有调用 kfree()。
     *   因此不会释放对应的数据物理页。
     */
    if (pte)
      *pte = 0;
  }

  /*
   * 8. 清理空的中间页表。
   *
   * 撤销叶子映射后，
   * 某些 L0 或 L1 页表可能已经没有有效页表项。
   *
   * prune_empty_tables()：
   *   递归检查并释放这些空页表，
   *   避免页表自身占用的物理页泄漏。
   *
   * 参数 2 表示从 Sv39 的 L2 根页表开始检查。
   */
  prune_empty_tables(pagetable, 2);

  // 映射失败。
  return -1;
}

static void
kvmmap(pagetable_t table, uint64 va, uint64 pa, uint64 size, int perm)
{
  if (mappages(table, va, size, pa, perm) < 0) {
    printf("kvmmap failed\n");
    for (;;)
      asm volatile("wfi");
  }
}

void
kvminit(void)
{
  kernel_pagetable = (pagetable_t)kalloc();//分配根页表
  if (!kernel_pagetable)
    for (;;)
      asm volatile("wfi");
  bytes_zero(kernel_pagetable, PGSIZE);//清空根页表
  //kvmmap(页表, 虚拟地址, 物理地址, 大小, 权限);
  kvmmap(kernel_pagetable, UART0, UART0, PGSIZE, PTE_R | PTE_W); //虚拟地址 UART0-》物理地址 UART0
  kvmmap(kernel_pagetable, VIRTIO0, VIRTIO0, PGSIZE, PTE_R | PTE_W);
  kvmmap(kernel_pagetable, 0x100000, 0x100000, PGSIZE, PTE_R | PTE_W);
  kvmmap(kernel_pagetable, PLIC, PLIC, 0x4000000, PTE_R | PTE_W); //把从 PLIC 开始的 0x4000000 字节（64 MiB）设备地址范围映射到内核页表中，赋予读写权限。这样内核就能够访问中断控制器的寄存器。
  kvmmap(kernel_pagetable, KERNBASE, KERNBASE,
         (uint64)etext - KERNBASE, PTE_R | PTE_X); //映射内核代码段
  kvmmap(kernel_pagetable, (uint64)etext, (uint64)etext,
         PHYSTOP - (uint64)etext, PTE_R | PTE_W);//映射内核数据和剩余物理内存
  kvmmap(kernel_pagetable, TRAMPOLINE, (uint64)trampoline,
         PGSIZE, PTE_R | PTE_X);//映射 Trampoline，TRAMPOLINE 是高地址的固定虚拟地址。trampoline 则是汇编文件中定义的符号：
  proc_mapstacks(kernel_pagetable);//映射进程内核栈
}
//将 kvminit() 创建好的内核页表加载到 CPU 的 satp 寄存器中，启用 Sv39 虚拟地址转换，并通过 sfence_vma() 同步地址翻译缓存。
void
kvminithart(void)
{
  sfence_vma();//，同步此前的页表内存操作与后续地址翻译，并使相关旧的地址翻译缓存失效。
  w_satp(MAKE_SATP(kernel_pagetable));//kernel_pagetable：内核根页表的地址。MAKE_SATP()：将根页表的物理页号与 Sv39 模式等信息组合成 satp 所需的值。w_satp()：将该值写入 CPU 的 satp 寄存器。
  sfence_vma();
}

pagetable_t
uvmcreate(void)
{
  pagetable_t table = (pagetable_t)kalloc();
  if (table)
    bytes_zero(table, PGSIZE);
  return table;
}

uint64
walkaddr(pagetable_t table, uint64 va)
{
  if (va >= MAXVA)
    return 0;
  pte_t *pte = walk(table, va, 0);
  if (!pte || (*pte & (PTE_V | PTE_U)) != (PTE_V | PTE_U))
    return 0;
  return PTE2PA(*pte);
}

void
uvmunmap(pagetable_t table, uint64 va, uint64 npages, int do_free)
{
  for (uint64 i = 0; i < npages; i++, va += PGSIZE) {
    pte_t *pte = walk(table, va, 0);
    if (!pte || !(*pte & PTE_V))
      continue;
    if ((*pte & (PTE_R | PTE_W | PTE_X)) == 0)
      continue;
    if (do_free)
      kfree((void *)PTE2PA(*pte));
    *pte = 0;
  }
}
/*
 * uvmalloc()：扩展用户进程的虚拟地址空间。
 *
 * 参数：
 *   table：进程的用户页表
 *   oldsz：原来的用户地址空间大小（结束位置）
 *   newsz：扩展后的用户地址空间大小（结束位置）
 *   perm ：新增页面的权限，如 PTE_W、PTE_X
 *
 * 核心流程：
 * 1. 检查新地址空间大小是否合法
 * 2. 从 oldsz 向上页对齐的位置开始
 * 3. 逐页分配 4KB 物理内存
 * 4. 将新物理页清零
 * 5. 建立虚拟地址到物理地址的映射
 * 6. 若失败，回滚本次已经分配和映射的页面
 */

uint64
uvmalloc(pagetable_t table, uint64 oldsz, uint64 newsz, int perm)
{
  /*
   * 1. 检查地址空间大小是否合法。
   *
   * newsz < oldsz：
   *   本函数只负责扩展内存，不负责缩小。
   *
   * newsz >= TRAPFRAME：
   *   用户内存不能扩展到 TRAPFRAME 所在的高地址区域，
   *   避免与系统保留的特殊映射发生冲突。
   */
  if (newsz < oldsz || newsz >= TRAPFRAME)
    return 0;

  /*
   * 2. 计算需要开始分配的虚拟地址。
   *
   * PGROUNDUP(oldsz)：
   *   将 oldsz 向上对齐到 4KB 页边界。
   *
   * 因为 oldsz 之前所在的页面可能已经分配，
   * 所以只需要从下一个未分配的完整页面开始。
   */
  uint64 begin = PGROUNDUP(oldsz);

  // a 表示当前需要分配的虚拟页起始地址。
  uint64 a;

  /*
   * 3. 逐页扩展用户地址空间。
   *
   * 每次循环处理一个 4KB 页面。
   *
   * a 从 begin 开始，
   * 每次增加 PGSIZE（4096 字节），
   * 直到覆盖 newsz 所需要的全部页面。
   */
  for (a = begin; a < newsz; a += PGSIZE) {

    /*
     * 4. 分配一个新的 4KB 物理页。
     *
     * kalloc() 从物理页分配器中寻找空闲页，
     * 将其标记为已分配，并返回物理页地址。
     */
    void *mem = kalloc();

    // 如果没有空闲物理页，进入失败处理。
    if (!mem)
      goto fail;

    /*
     * 5. 清空新分配的物理页。
     *
     * 将整个 4KB 页面初始化为 0，
     * 防止旧内存数据被新进程读取。
     *
     * 也为 BSS 等需要零初始化的区域提供支持。
     */
    bytes_zero(mem, PGSIZE);

    /*
     * 6. 建立用户虚拟地址到物理地址的映射。
     *
     * table：
     *   当前进程的用户页表。
     *
     * a：
     *   当前虚拟页的起始地址。
     *
     * PGSIZE：
     *   映射长度为一个 4KB 页面。
     *
     * (uint64)mem：
     *   刚刚分配的物理页起始地址。
     *
     * PTE_R：
     *   允许读取。
     *
     * PTE_U：
     *   允许用户态访问。
     *
     * perm：
     *   调用者指定的额外权限。
     *
     * mappages() 内部调用 walk() 查找或创建 PTE，
     * 然后写入物理页号、权限及 PTE_V 有效位。
     */
    if (mappages(table, a, PGSIZE, (uint64)mem,
                 PTE_R | PTE_U | perm) < 0) {

      /*
       * 如果映射失败：
       *
       * 当前物理页尚未成功建立映射，
       * 因此需要单独调用 kfree() 释放。
       *
       * 随后进入统一失败处理。
       */
      kfree(mem);
      goto fail;
    }
  }

  /*
   * 7. 所有页面分配并映射成功。
   *
   * 返回新的用户地址空间大小。
   *
   * 注意：
   * 返回的是 newsz，不是物理页地址。
   */
  return newsz;

fail:
  /*
   * 8. 回滚本次已经成功映射的页面。
   *
   * begin：
   *   本次扩展的起始页地址。
   *
   * a：
   *   当前发生失败的虚拟页地址。
   *
   * (a - begin) / PGSIZE：
   *   此前成功映射的页面数量。
   */
  if (a > begin)
    uvmunmap(table, begin, (a - begin) / PGSIZE, 1);

  /*
   * uvmunmap() 最后一个参数为 1：
   *   不仅解除虚拟地址映射，
   *   还调用 kfree() 释放对应的物理页。
   */

  /*
   * 9. 清理回滚后不再使用的中间页表。
   *
   * prune_empty_tables() 递归检查三级页表，
   * 释放已经没有有效 PTE 的中间页表。
   *
   * 根页表本身保留。
   */
  prune_empty_tables(table, 2);

  // 扩展失败。
  return 0;
}

uint64
uvmdealloc(pagetable_t table, uint64 oldsz, uint64 newsz)
{
  if (newsz >= oldsz)
    return oldsz;
  uint64 start = PGROUNDUP(newsz);
  uint64 end = PGROUNDUP(oldsz);
  if (end > start)
    uvmunmap(table, start, (end - start) / PGSIZE, 1);
  prune_empty_tables(table, 2);
  return newsz;
}

static void
freewalk(pagetable_t table)
{
  for (int i = 0; i < 512; i++) {
    pte_t pte = table[i];
    if (!(pte & PTE_V))
      continue;
    if ((pte & (PTE_R | PTE_W | PTE_X)) == 0)
      freewalk((pagetable_t)PTE2PA(pte));
    table[i] = 0;
  }
  kfree(table);
}

void
uvmfree(pagetable_t table, uint64 sz)
{
  if (sz)
    uvmunmap(table, 0, PGROUNDUP(sz) / PGSIZE, 1);
  freewalk(table);
}

int
uvmcopy(pagetable_t old, pagetable_t new, uint64 sz)
{
  for (uint64 va = 0; va < PGROUNDUP(sz); va += PGSIZE) {
    pte_t *pte = walk(old, va, 0);
    if (!pte || !(*pte & PTE_V))
      continue;
    if (!(*pte & PTE_U))
      continue;
    uint64 pa = PTE2PA(*pte);
    uint64 flags = PTE_FLAGS(*pte);
    if (flags & PTE_W) {
      flags = (flags & ~PTE_W) | PTE_COW;
#if LAB5_REFCNT_SCHEME == 0
      if (kref_get(pa) >= 2)
        flags |= PTE_RSW1;
#endif
      *pte = PA2PTE(pa) | flags;
    }
    if (mappages(new, va, PGSIZE, pa, flags) < 0)
      goto fail;
    kref_inc(pa);
  }
  sfence_vma();
  return 0;
fail:
  sfence_vma();
  uvmunmap(new, 0, PGROUNDUP(sz) / PGSIZE, 1);
  prune_empty_tables(new, 2);
  return -1;
}

int
cow_alloc(pagetable_t table, uint64 fault_va)
{
  if (fault_va >= MAXVA)
    return -1;
  uint64 va = PGROUNDDOWN(fault_va);

  acquire(&cow_lock);
  pte_t *pte = walk(table, va, 0);
  if (!pte || !(*pte & PTE_V) || !(*pte & PTE_U)) {
    release(&cow_lock);
    return -1;
  }
  if (*pte & PTE_W) {
    release(&cow_lock);
    return 0;
  }
  if (!(*pte & PTE_COW)) {
    release(&cow_lock);
    return -1;
  }

  uint64 old_pa = PTE2PA(*pte);
  uint16 refs = kref_get(old_pa);
  if (refs == 0) {
    release(&cow_lock);
    return -1;
  }
  if (refs == 1) {
    *pte = PA2PTE(old_pa) |
           ((PTE_FLAGS(*pte) & ~(PTE_COW | PTE_RSW1)) | PTE_W);
    sfence_vma();
    release(&cow_lock);
    return 0;
  }

  void *new_pa = kalloc();
  if (!new_pa) {
    release(&cow_lock);
    return -1;
  }
  bytes_copy(new_pa, (void *)old_pa, PGSIZE);
  *pte = PA2PTE(new_pa) |
         ((PTE_FLAGS(*pte) & ~(PTE_COW | PTE_RSW1)) | PTE_W);

  struct proc *p = myproc();
  if (p) {
    p->cow_copies++;
    if (p->cow_copies == LAB5_COW_BUDGET)
      printf("[cow] pid=%d reached LAB5_COW_BUDGET=%d, downgrade: continue copying\n",
             p->pid, LAB5_COW_BUDGET);
  }
  kcow_record_copy();
  kfree((void *)old_pa);
  sfence_vma();
  release(&cow_lock);
  return 0;
}

int
uvm_check_range(pagetable_t table, uint64 limit, uint64 va, uint64 n, int perm)
{
  if (va + n < va || va + n > limit)
    return 0;
  for (uint64 page = PGROUNDDOWN(va); n && page < va + n; page += PGSIZE) {
    pte_t *pte = walk(table, page, 0);
    if (!pte || (*pte & (PTE_V | PTE_U)) != (PTE_V | PTE_U))
      return 0;
    if (!(*pte & perm) && !(perm == PTE_W && (*pte & PTE_COW)))
      return 0;
  }
  return 1;
}

int
copyout(pagetable_t table, uint64 limit, uint64 dst, const void *src,
        uint64 len)
{
  const uchar *from = src;
  if (dst + len < dst || dst + len > limit)
    return -1;
  while (len) {
    uint64 va = PGROUNDDOWN(dst);
    pte_t *pte = walk(table, va, 0);
    if (!pte || (*pte & (PTE_V | PTE_U)) != (PTE_V | PTE_U))
      return -1;
    if (!(*pte & PTE_W)) {
      if (!(*pte & PTE_COW) || cow_alloc(table, va) < 0)
        return -1;
      pte = walk(table, va, 0);
      if (!pte || !(*pte & PTE_W))
        return -1;
    }
    uint64 n = PGSIZE - (dst - va);
    if (n > len)
      n = len;
    bytes_copy((void *)(PTE2PA(*pte) + dst - va), from, n);
    dst += n;
    from += n;
    len -= n;
  }
  return 0;
}

int
copyin(pagetable_t table, uint64 limit, void *dst, uint64 src, uint64 len)
{
  uchar *to = dst;
  if (src + len < src || src + len > limit)
    return -1;
  while (len) {
    uint64 va = PGROUNDDOWN(src);
    uint64 pa = walkaddr(table, va);
    if (!pa)
      return -1;
    uint64 n = PGSIZE - (src - va);
    if (n > len)
      n = len;
    bytes_copy(to, (void *)(pa + src - va), n);
    src += n;
    to += n;
    len -= n;
  }
  return 0;
}

int
copyinstr(pagetable_t table, uint64 limit, char *dst, uint64 src, uint64 max)
{
  for (uint64 i = 0; i < max; i++) {
    if (src + i < src || src + i >= limit ||
        copyin(table, limit, &dst[i], src + i, 1) < 0)
      return -1;
    if (dst[i] == 0)
      return i;
  }
  if (max)
    dst[max - 1] = 0;
  return -1;
}

static void
raw_string(const char *s)
{
  int n = 0;
  while (s[n]) n++;
  console_write(s, n);
}

static void
raw_char(char c)
{
  console_write(&c, 1);
}

static void
raw_hex(uint64 value)
{
  char digits[16];
  int n = 0;
  do {
    int d = value & 15;
    digits[n++] = d < 10 ? '0' + d : 'a' + d - 10;
    value >>= 4;
  } while (value);
  while (n) raw_char(digits[--n]);
}

static void
raw_perm(pte_t pte)
{
  raw_char((pte & PTE_R) ? 'r' : '-');
  raw_char((pte & PTE_W) ? 'w' : '-');
  raw_char((pte & PTE_X) ? 'x' : '-');
  raw_char((pte & PTE_U) ? 'u' : '-');
}

static void
dump_level(pagetable_t table, int level, uint64 prefix)
{
  for (int i = 0; i < 512; i++) {
    pte_t pte = table[i];
    if (!(pte & PTE_V))
      continue;
    uint64 va = prefix | ((uint64)i << PXSHIFT(level));
    if (pte & (PTE_R | PTE_W | PTE_X)) {
      raw_string("LEAF va=0x"); raw_hex(va);
      raw_string(" pa=0x"); raw_hex(PTE2PA(pte));
      raw_string(" perm="); raw_perm(pte); raw_char('\n');
    } else {
      raw_char('L'); raw_char('0' + level); raw_string(" va=0x");
      raw_hex(va); raw_string(" pa=0x"); raw_hex(PTE2PA(pte));
      raw_string(" perm=----\n");
      dump_level((pagetable_t)PTE2PA(pte), level - 1, va);
    }
  }
}

void
dump_pagetable(pagetable_t table)
{
  /* Lab1's banner protocol appends '.' after printf's trailing newline. */
  raw_char('\n');
  raw_string("DUMP-PAGETABLE begin\n");
  dump_level(table, 2, 0);
  raw_string("DUMP-PAGETABLE end\n");
}
