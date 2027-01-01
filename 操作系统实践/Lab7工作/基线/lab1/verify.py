#!/usr/bin/env python3
"""Compare two fresh QEMU boots with expect_banner.txt and inspect trap logs."""

from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent.parent
EXPECTED = (ROOT / "expect_banner.txt").read_bytes()
QEMU = [
    "qemu-system-riscv64", "-machine", "virt", "-bios", "none",
    "-kernel", str(ROOT / "kernel/kernel"), "-nographic",
]


def boot_once(number: int) -> bytes:
    with tempfile.TemporaryDirectory(prefix="lab1-qemu-") as directory:
        trap_log = Path(directory) / "interrupts.log"
        process = subprocess.Popen(
            QEMU + ["-d", "int", "-D", str(trap_log)],
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        try:
            stdout, stderr = process.communicate(timeout=2)
        except subprocess.TimeoutExpired:
            process.terminate()
            stdout, stderr = process.communicate(timeout=2)

        if stdout != EXPECTED:
            limit = min(len(stdout), len(EXPECTED))
            offset = next((i for i in range(limit) if stdout[i] != EXPECTED[i]), limit)
            raise AssertionError(
                f"boot {number}: UART mismatch at byte {offset}; "
                f"actual={stdout[offset:offset + 40]!r}, "
                f"expected={EXPECTED[offset:offset + 40]!r}; "
                f"lengths={len(stdout)}/{len(EXPECTED)}; stderr={stderr!r}"
            )
        log = trap_log.read_text(errors="replace")
        if log.strip():
            raise AssertionError(f"boot {number}: QEMU -d int reported: {log[:500]}")
        return stdout


def main() -> int:
    subprocess.run(["make", "kernel/kernel"], cwd=ROOT, check=True)
    first = boot_once(1)
    second = boot_once(2)
    assert first == second
    print(f"PASS: {len(EXPECTED)} UART bytes match on both boots; no trap log")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (AssertionError, OSError, subprocess.CalledProcessError) as error:
        sys.exit(f"FAIL: {error}")
