# lab1 骨架 Makefile(课程提供;新增源文件时把它加进 OBJS)
CC   = riscv64-unknown-elf-gcc
LD   = riscv64-unknown-elf-ld
CFLAGS = -Wall -Werror -O -std=gnu99 -mcmodel=medany -ffreestanding \
         -nostdlib -fno-common -ggdb -march=rv64gc -fno-stack-protector -fno-pie
QEMU = qemu-system-riscv64
ifneq ($(LAB6_SELFTEST),)
CFLAGS += -DLAB6_SELFTEST
endif
# Linux/课程环境通常使用 unknown-elf 前缀，Homebrew 使用 elf 前缀。
OBJCOPY ?= $(or $(shell command -v riscv64-unknown-elf-objcopy 2>/dev/null),\
	$(shell command -v riscv64-elf-objcopy 2>/dev/null),riscv64-unknown-elf-objcopy)

OBJS = kernel/entry.o kernel/start.o kernel/kernelvec.o kernel/trampoline.o \
	kernel/plic.o kernel/console.o kernel/printf.o kernel/spinlock.o kernel/swtch.o \
	kernel/proc.o kernel/trap.o kernel/syscall.o kernel/kalloc.o kernel/vm.o \
	kernel/main.o kernel/virtio_disk.o kernel/crash.o kernel/fs.o kernel/bio.o \
	kernel/log.o kernel/sleeplock.o kernel/file.o kernel/sysfile.o kernel/kstring.o
#把启动入口、特权级配置、控制台、格式化输出和主函数分成五个模块。
.PHONY: kernel
kernel: kernel/kernel

kernel/kernel: $(OBJS) kernel/kernel.ld
	$(LD) -T kernel/kernel.ld -o $@ $(OBJS)

%.o: %.c
	$(CC) $(CFLAGS) -MMD -MP -Ikernel -c -o $@ $<

-include $(OBJS:.o=.d)

%.o: %.S
	$(CC) $(CFLAGS) -Ikernel -c -o $@ $<

# User ELF programs installed in the root directory of fs.img.
UPROGS = sh hi spin badecall bufstorm badaccess memcap crosspage
UPROGS += bench lottery_test stride_test
UPROGS += zerocopy cowpair echo cowtest
UPROGS += fsstress cat crashtest fstest

UFLAGS = -Wall -Werror -O -std=gnu99 -mcmodel=medany -ffreestanding \
	 -nostdlib -fno-common -ggdb -march=rv64gc \
	 -fno-stack-protector -fno-pie -mno-relax -I. -DSID=2024302111036

# usys 桩由课程赠送的 Perl 脚本生成。
user/usys.S: user/usys.pl
	perl user/usys.pl > user/usys.S

USER_LIB = user-flat/ulib.o user-flat/printf.o user-flat/usys.o user-flat/common.o
.SECONDARY: $(USER_LIB)
user-flat/%.o: user/%.c user/user.h
	mkdir -p user-flat
	$(CC) $(UFLAGS) -Iuser -c $< -o $@

user-flat/usys.o: user/usys.S kernel/syscall.h
	mkdir -p user-flat
	$(CC) $(UFLAGS) -Iuser -c $< -o $@

user-flat/%.elf: user-flat/%.o $(USER_LIB) user/user.ld
	$(LD) -T user/user.ld -o $@ $< $(USER_LIB)

user/_%: user-flat/%.elf
	$(OBJCOPY) -S $< $@

HOSTCC ?= cc
FSIMAGE ?= fs.img
QEMUOPTS_FS = -global virtio-mmio.force-legacy=false \
	-drive file=$(FSIMAGE),if=none,format=raw,id=x0,cache=writethrough \
	-device virtio-blk-device,drive=x0,bus=virtio-mmio-bus.0

mkfs/mkfs: mkfs/mkfs.c kernel/fs.h kernel/param.h kernel/types.h kernel/stat.h kernel/course_sid.h
	$(HOSTCC) -Wall -Werror -I. -o $@ $<

fs.img: mkfs/mkfs $(addprefix user/_,$(UPROGS))
	./mkfs/mkfs $@ $(addprefix user/_,$(UPROGS))

.PHONY: fsimg qemu clean
fsimg: fs.img

qemu: kernel/kernel $(FSIMAGE)
	$(QEMU) -machine virt -bios none -kernel kernel/kernel -nographic -smp 1 $(QEMUOPTS_FS)

clean:
	rm -f kernel/*.o kernel/*.d kernel/kernel user/usys.S user/_* mkfs/mkfs fs.img
	rm -rf user-flat
