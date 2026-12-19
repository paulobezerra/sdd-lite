"""Classic BPF seccomp filter denying process spawning while allowing threads.

Denies fork, vfork, execveat, clone3, and non-thread clone ((flags & CLONE_THREAD) == 0)
with EPERM. Standard library only.
"""
from __future__ import annotations

import errno
import os
import platform
import struct

# BPF instruction classes and opcodes
BPF_LD = 0x00
BPF_W = 0x00
BPF_ABS = 0x20
BPF_JMP = 0x05
BPF_JEQ = 0x10
BPF_JSET = 0x40
BPF_K = 0x00
BPF_RET = 0x06

SECCOMP_RET_ALLOW = 0x7FFF0000
SECCOMP_RET_ERRNO = 0x00050000
RET_EPERM = SECCOMP_RET_ERRNO | (errno.EPERM & 0x0000FFFF)

# Offsets in struct seccomp_data
OFFSET_NR = 0
OFFSET_ARCH = 4
OFFSET_ARGS0 = 16  # low 32 bits of args[0] on little-endian Linux

AUDIT_ARCH_X86_64 = 0xC000003E
AUDIT_ARCH_AARCH64 = 0xC00000B7

CLONE_THREAD = 0x00010000

# Syscall numbers per architecture
_ARCH_SPECS: dict[str, dict[str, object]] = {
    "x86_64": {
        "audit_arch": AUDIT_ARCH_X86_64,
        "deny_unconditional": (57, 58, 322, 435),  # fork, vfork, execveat, clone3
        "clone_nr": 56,
    },
    "amd64": {
        "audit_arch": AUDIT_ARCH_X86_64,
        "deny_unconditional": (57, 58, 322, 435),
        "clone_nr": 56,
    },
    "aarch64": {
        "audit_arch": AUDIT_ARCH_AARCH64,
        "deny_unconditional": (281, 435),  # execveat, clone3 (aarch64 has no fork/vfork)
        "clone_nr": 220,
    },
    "arm64": {
        "audit_arch": AUDIT_ARCH_AARCH64,
        "deny_unconditional": (281, 435),
        "clone_nr": 220,
    },
}


def _stmt(code: int, k: int) -> bytes:
    return struct.pack("=HBBI", code, 0, 0, k)


def _jump(code: int, k: int, jt: int, jf: int) -> bytes:
    return struct.pack("=HBBI", code, jt, jf, k)


def supported_arch(machine: str | None = None) -> str | None:
    arch = (machine or platform.machine()).lower()
    return arch if arch in _ARCH_SPECS else None


def build_deny_spawn_bpf(machine: str | None = None) -> bytes:
    """Build a raw classic-BPF seccomp program suitable for `bwrap --seccomp <fd>`."""
    arch = supported_arch(machine)
    if arch is None:
        raise ValueError(f"unsupported architecture for seccomp-bpf: {machine or platform.machine()}")
    spec = _ARCH_SPECS[arch]
    audit_arch = int(spec["audit_arch"])  # type: ignore[arg-type]
    deny_nrs: tuple[int, ...] = spec["deny_unconditional"]  # type: ignore[assignment]
    clone_nr = int(spec["clone_nr"])  # type: ignore[arg-type]

    # Build instructions using symbolic labels resolved to relative jumps
    insns: list[tuple[int, int, str | None, str | None]] = []
    # 0: load arch
    insns.append((BPF_LD | BPF_W | BPF_ABS, OFFSET_ARCH, None, None))
    # 1: if arch == audit_arch -> check_nr, else -> deny
    insns.append((BPF_JMP | BPF_JEQ | BPF_K, audit_arch, "check_nr", "deny"))

    labels: dict[str, int] = {}
    labels["check_nr"] = len(insns)
    insns.append((BPF_LD | BPF_W | BPF_ABS, OFFSET_NR, None, None))

    for nr in deny_nrs:
        insns.append((BPF_JMP | BPF_JEQ | BPF_K, nr, "deny", None))

    # If clone_nr -> check_clone, else -> allow
    insns.append((BPF_JMP | BPF_JEQ | BPF_K, clone_nr, "check_clone", "allow"))

    labels["check_clone"] = len(insns)
    insns.append((BPF_LD | BPF_W | BPF_ABS, OFFSET_ARGS0, None, None))
    # If CLONE_THREAD bit is set -> allow, else -> deny
    insns.append((BPF_JMP | BPF_JSET | BPF_K, CLONE_THREAD, "allow", "deny"))

    labels["allow"] = len(insns)
    insns.append((BPF_RET | BPF_K, SECCOMP_RET_ALLOW, None, None))

    labels["deny"] = len(insns)
    insns.append((BPF_RET | BPF_K, RET_EPERM, None, None))

    out = bytearray()
    for idx, (code, k, jt_lbl, jf_lbl) in enumerate(insns):
        if jt_lbl is None and jf_lbl is None:
            out.extend(_stmt(code, k))
        else:
            jt = (labels[jt_lbl] - idx - 1) if jt_lbl is not None else 0
            jf = (labels[jf_lbl] - idx - 1) if jf_lbl is not None else 0
            if jt < 0 or jf < 0 or jt > 255 or jf > 255:
                raise RuntimeError("BPF jump offset out of range")
            out.extend(_jump(code, k, jt, jf))
    return bytes(out)


def open_seccomp_fd(machine: str | None = None) -> int:
    """Create a readable inheritable pipe fd containing the BPF program for bwrap --seccomp."""
    bpf = build_deny_spawn_bpf(machine)
    r_fd, w_fd = os.pipe()
    try:
        os.set_inheritable(r_fd, True)
        view = memoryview(bpf)
        written = 0
        while written < len(bpf):
            written += os.write(w_fd, view[written:])
    except BaseException:
        os.close(r_fd)
        raise
    finally:
        os.close(w_fd)
    return r_fd
