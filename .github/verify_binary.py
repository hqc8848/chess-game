#!/usr/bin/env python3
"""Fail when a packaged binary does not match its release target."""

from __future__ import annotations

import struct
import sys
from pathlib import Path

CPU_TYPE_ARM64 = 0x0100000C


def verify_pe(data: bytes) -> str:
    if data[:2] != b"MZ":
        return "not a PE executable"
    pe_offset = struct.unpack_from("<I", data, 0x3C)[0]
    if data[pe_offset:pe_offset + 4] != b"PE\0\0":
        return "missing PE signature"
    machine = struct.unpack_from("<H", data, pe_offset + 4)[0]
    return {0x8664: "x86_64"}.get(machine, f"PE machine 0x{machine:04x}")


def verify_elf(data: bytes) -> str:
    if data[:4] != b"\x7fELF" or data[4:6] != b"\x02\x01":
        return "not a 64-bit little-endian ELF"
    machine = struct.unpack_from("<H", data, 18)[0]
    return {62: "x86_64", 183: "aarch64"}.get(machine, f"ELF machine {machine}")


def verify_macho(data: bytes) -> str:
    magic = data[:4]
    if magic == b"\xcf\xfa\xed\xfe":
        cpu = struct.unpack_from("<I", data, 4)[0]
        return "arm64" if cpu == CPU_TYPE_ARM64 else f"Mach-O cpu 0x{cpu:08x}"
    if magic in (b"\xca\xfe\xba\xbe", b"\xca\xfe\xba\xbf"):
        count = struct.unpack_from(">I", data, 4)[0]
        stride = 20 if magic == b"\xca\xfe\xba\xbe" else 32
        cpus = [struct.unpack_from(">I", data, 8 + i * stride)[0] for i in range(count)]
        return "arm64" if CPU_TYPE_ARM64 in cpus else "fat Mach-O without arm64 slice"
    return "not a 64-bit Mach-O executable"


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit("usage: verify_binary.py PATH TARGET")
    path = Path(sys.argv[1])
    target = sys.argv[2]
    data = path.read_bytes()
    if target == "windows-x86_64":
        expected, actual = "x86_64", verify_pe(data)
    elif target.startswith("linux-"):
        expected, actual = target.removeprefix("linux-"), verify_elf(data)
    elif target == "macos-arm64":
        expected, actual = "arm64", verify_macho(data)
    else:
        raise SystemExit(f"unknown target: {target}")
    if actual != expected:
        raise SystemExit(f"{path.name}: expected {expected}, got {actual}")
    print(f"{path.name}: {actual} binary verified for {target}")


if __name__ == "__main__":
    main()
