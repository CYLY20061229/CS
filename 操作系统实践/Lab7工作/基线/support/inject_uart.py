#!/usr/bin/env python3
"""向 Lab2 QEMU 串口发送脚本化输入并检查输出。"""

import argparse
import os
import re
import selectors
import subprocess
import sys
import time

QEMU_ARGS = ["-machine", "virt", "-bios", "none", "-kernel", "kernel/kernel",
             "-m", "128M", "-smp", "1", "-nographic"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", required=True)
    ap.add_argument("--script", required=True)
    ap.add_argument("--log", default="inject_uart.log")
    args = ap.parse_args()

    with open(args.script, encoding="utf-8") as source:
        commands = [line.strip() for line in source
                    if line.strip() and not line.startswith("#")]

    proc = subprocess.Popen(["qemu-system-riscv64"] + QEMU_ARGS,
                            cwd=args.tree, stdin=subprocess.PIPE,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            bufsize=0)
    selector = selectors.DefaultSelector()
    selector.register(proc.stdout, selectors.EVENT_READ)
    output = ""
    log = open(args.log, "w", encoding="utf-8")

    def drain():
        nonlocal output
        for key, _ in selector.select(0):
            chunk = os.read(key.fd, 4096)
            if chunk:
                text = chunk.decode("utf-8", "ignore")
                output += text
                log.write(text)
                log.flush()

    def expect(pattern, timeout=10):
        start = time.time()
        while time.time() - start < timeout:
            drain()
            if re.search(pattern, output, re.M):
                return True
            time.sleep(0.05)
        return False

    boot_ok = expect(r"sh> ")
    print(f"boot {'ok' if boot_ok else 'TIMEOUT'}")
    failures = 0 if boot_ok else 1

    for line in commands:
        parts = line.split(None, 1)
        op = parts[0].upper()
        arg = parts[1] if len(parts) > 1 else ""
        if op == "WAIT":
            time.sleep(int(arg) / 1000)
        elif op == "SEND":
            proc.stdin.write((arg + "\n").encode())
            proc.stdin.flush()
            time.sleep(0.05)
        elif op == "SENDRAW":
            proc.stdin.write(arg.encode())
            proc.stdin.flush()
        elif op == "REPEAT":
            count, text = arg.split(None, 1)
            for _ in range(int(count)):
                proc.stdin.write((text + "\n").encode())
                proc.stdin.flush()
                time.sleep(0.05)
        elif op == "EXPECT":
            hit = expect(arg)
            print(f"EXPECT {arg!r}: {'PASS' if hit else 'FAIL'}")
            failures += 0 if hit else 1
        drain()

    time.sleep(0.2)
    drain()
    try:
        proc.stdin.write(b"\x01x")
        proc.stdin.flush()
        proc.wait(timeout=2)
    except Exception:
        proc.kill()
    log.close()
    print(f"log -> {args.log}; failures {failures}")
    return failures


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
