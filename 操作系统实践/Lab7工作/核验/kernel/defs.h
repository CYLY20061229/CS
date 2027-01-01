#ifndef KERNEL_DEFS_H
#define KERNEL_DEFS_H

#include "types.h"
#include "riscv.h"

struct buf;
struct file;
struct inode;
struct sleeplock;
struct spinlock;
struct stat;
struct superblock;

void panic(const char *) __attribute__((noreturn));
void printf(const char *, ...);
void *memset(void *, int, uint64);
void *memmove(void *, const void *, uint64);
void *kalloc(void);
void sleep(void *, struct spinlock *);
void wakeup(void *);
int copyin(pagetable_t, uint64, void *, uint64, uint64);
int copyout(pagetable_t, uint64, uint64, const void *, uint64);
int uvm_check_range(pagetable_t, uint64, uint64, uint64, int);
int argint(int);
uint64 argaddr(int);
int argstr(int, char *, int);

void initsleeplock(struct sleeplock *, char *);
void acquiresleep(struct sleeplock *);
void releasesleep(struct sleeplock *);
int holdingsleep(struct sleeplock *);
void binit(void);
struct buf *bread(uint, uint);
void bwrite(struct buf *);
void brelse(struct buf *);
void bpin(struct buf *);
void bunpin(struct buf *);
void bio_selftest(void);
void virtio_disk_init(void);
void virtio_disk_rw(struct buf *, int);
void virtio_disk_intr(void);

void initlog(int, struct superblock *);
void begin_op(void);
void end_op(void);
void log_write(struct buf *);
void log_selftest(void);
int crash_should_fire(int);
void crash_at(int);
uint64 sys_crash_at(void);

void fsinit(int);
void iinit(void);
struct inode *ialloc(uint, short);
struct inode *idup(struct inode *);
void ilock(struct inode *);
void iunlock(struct inode *);
void iput(struct inode *);
void iunlockput(struct inode *);
void iupdate(struct inode *);
void itrunc(struct inode *);
void stati(struct inode *, struct stat *);
int readi(struct inode *, int, uint64, uint, uint);
int writei(struct inode *, int, uint64, uint, uint);
int namecmp(const char *, const char *);
struct inode *dirlookup(struct inode *, char *, uint *);
int dirlink(struct inode *, char *, uint);
struct inode *namei(char *);
struct inode *nameiparent(char *, char *);

void fileinit(void);
struct file *filealloc(void);
struct file *filedup(struct file *);
void fileclose(struct file *);
int filestat(struct file *, uint64);
int fileread(struct file *, uint64, int);
int filewrite(struct file *, uint64, int);
int console_read(char *, int);
int console_write(const char *, int);

uint64 sys_dup(void);
uint64 sys_read(void);
uint64 sys_write(void);
uint64 sys_close(void);
uint64 sys_fstat(void);
uint64 sys_link(void);
uint64 sys_unlink(void);
uint64 sys_open(void);
uint64 sys_mkdir(void);
uint64 sys_mknod(void);
uint64 sys_chdir(void);

#endif
