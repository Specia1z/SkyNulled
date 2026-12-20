#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Novaix (linux/amd64) 一键解锁脚本 —— 不依赖固定地址，自动适配后续版本。

定位方式：
  1. 解析 Go .gopclntab 符号表，按函数名定位目标函数（重新编译/更新后地址自动跟随）；
  2. 符号缺失时，用 AOB 通配字节特征码在 .text 中扫描兜底。
补丁内容：
  * feature.(*Registry).IsPaid        -> 恒返回 true（解锁全部付费功能与不限节点数）
  * license.(*Checker).IsAbnormal     -> 恒返回 false
  * handler/system.buildLicenseResponse 的“无授权信息”分支 -> licensed=true
    （配合 IsPaid 补丁，接口返回 licensed:true, edition:paid）

用法：
  python3 novaix_unlock.py novaix                # 输出 novaix.nulled
  python3 novaix_unlock.py novaix -o novaix.nulled
  python3 novaix_unlock.py novaix --aob-only     # 强制只用 AOB 模式
"""
import argparse
import hashlib
import re
import struct
from pathlib import Path

# ------------------------------------------------------------------ 目标符号
SYMBOL_SUFFIX = {
    "IsPaid": "internal/pkg/feature.(*Registry).IsPaid",
    "IsAbnormal": "internal/pkg/license.(*Checker).IsAbnormal",
    "buildLicenseResponse": "internal/handler/system.buildLicenseResponse",
}

# 入口补丁（x86-64）
ENTRY_PATCH = {
    "IsPaid": bytes.fromhex("b801000000c3"),      # mov eax,1 ; ret
    "IsAbnormal": bytes.fromhex("31c0c3"),        # xor eax,eax ; ret
}
ENTRY_EXPECT = bytes.fromhex("493b6610")          # cmp rsp, [r14+0x10]（Go 栈检查开头）

# AOB 兜底特征（?? = 任意字节）
AOB_PATTERNS = {
    "IsPaid": (
        "49 3b 66 10 76 ?? 55 48 89 e5 48 83 ec 08 48 8b 08 48 85 c9 74 ?? "
        "48 89 44 24 18 48 8b 40 08 48 8b 49 20 ff d1 84 c0 74 ?? 31 c9 eb ??"
    ),
    "IsAbnormal": (
        "49 3b 66 10 76 ?? 55 48 89 e5 48 83 ec 28 8b 48 28 85 c9 75 ?? 90 "
        "48 8b 48 30 48 85 c9 75 ?? 31 c0 eb ??"
    ),
    "nilBranch": (
        "c6 44 24 30 ?? 48 89 44 24 38 48 89 5c 24 40 48 83 c4 20"
    ),
}

# buildLicenseResponse 中无授权信息分支的字节（movb $0, 0x30(%rsp) ...）
NIL_BRANCH_PATTERN = AOB_PATTERNS["nilBranch"]


# ------------------------------------------------------------------ ELF
class ELF:
    def __init__(self, data: bytes):
        self.data = data
        if data[:4] != b"\x7fELF" or data[4] != 2:
            raise ValueError("不是 ELF64 文件")
        self.machine = struct.unpack_from("<H", data, 0x12)[0]
        if self.machine != 0x3E:
            raise ValueError(f"仅支持 x86-64 (amd64) 可执行文件，当前 machine={self.machine:#x}")
        self.arch = "amd64"
        e_phoff = struct.unpack_from("<Q", data, 0x20)[0]
        e_shoff = struct.unpack_from("<Q", data, 0x28)[0]
        e_phentsize, e_phnum, e_shentsize, e_shnum, e_shstrndx = \
            struct.unpack_from("<HHHHH", data, 0x36)
        self.segments = []
        for i in range(e_phnum):
            o = e_phoff + i * e_phentsize
            p_type, p_flags, p_offset, p_vaddr, p_paddr, p_filesz, p_memsz, p_align = \
                struct.unpack_from("<IIQQQQQQ", data, o)
            self.segments.append({
                "type": p_type, "flags": p_flags, "off": p_offset,
                "vaddr": p_vaddr, "filesz": p_filesz, "memsz": p_memsz,
            })
        self.sections = {}
        if e_shoff and e_shnum:
            secs = []
            for i in range(e_shnum):
                o = e_shoff + i * e_shentsize
                secs.append(struct.unpack_from("<IIQQQQIIQQ", data, o))
            shstr = secs[e_shstrndx]
            for sh in secs:
                p = shstr[4] + sh[0]
                end = data.find(b"\0", p)
                name = data[p:end].decode("utf-8", "replace")
                self.sections[name] = {
                    "addr": sh[3], "off": sh[4], "size": sh[5],
                    "type": sh[1], "flags": sh[2],
                }

    def va_to_off(self, va: int) -> int:
        for s in self.segments:
            if s["type"] == 1 and s["vaddr"] <= va < s["vaddr"] + s["filesz"]:
                return s["off"] + (va - s["vaddr"])
        raise ValueError(f"VA {va:#x} 不在 PT_LOAD 段内")

    def off_to_va(self, off: int) -> int:
        for s in self.segments:
            if s["type"] == 1 and s["off"] <= off < s["off"] + s["filesz"]:
                return s["vaddr"] + (off - s["off"])
        raise ValueError(f"offset {off:#x} 不在 PT_LOAD 段内")

    def is_exec(self, va: int) -> bool:
        return any(s["type"] == 1 and (s["flags"] & 1) and
                   s["vaddr"] <= va < s["vaddr"] + s["filesz"] for s in self.segments)

    def section(self, name: str):
        return self.sections.get(name)


# ------------------------------------------------------------------ gopclntab
def find_text_base(elf: ELF, pclntab_va: int):
    d = elf.data
    pat = struct.pack("<Q", pclntab_va)
    for seg in elf.segments:
        if seg["type"] != 1 or seg["filesz"] < 0x100:
            continue
        start, end = seg["off"], seg["off"] + seg["filesz"]
        pos = d.find(pat, start, end)
        while pos >= 0:
            if pos + 24 * 8 <= len(d):
                w = struct.unpack_from("<24Q", d, pos)
                if w[0] == pclntab_va:
                    text, etext = w[22], w[23]
                    minpc, maxpc = w[20], w[21]
                    if (elf.is_exec(text) and etext > text and minpc <= text
                            and etext - text < 0x20000000):
                        return text
            pos = d.find(pat, pos + 1, end)
    return None


def parse_symbols(elf: ELF):
    sec = elf.section(".gopclntab")
    if not sec or sec["size"] < 0x40:
        return [], []
    d, off = elf.data, sec["off"]
    (magic, _pad, _min_lc, _ptr_size, nfunc, _nfiles, text_start,
     fn_off, _cu_off, _filetab_off, _pctab_off, pcln_off) = \
        struct.unpack_from("<IHBBQQQQQQQQ", d, off)
    if magic != 0xFFFFFFF1:
        return [], []
    text_base = text_start or find_text_base(elf, sec["addr"])
    if not text_base:
        return [], []
    syms = []
    ftab = off + pcln_off
    for i in range(nfunc):
        try:
            entryoff, funcoff = struct.unpack_from("<II", d, ftab + i * 8)
            fo = off + pcln_off + funcoff
            _ent, nameoff = struct.unpack_from("<Ii", d, fo)
            ns = off + fn_off + nameoff
            ne = d.find(b"\0", ns)
            if ne < 0:
                continue
            name = d[ns:ne].decode("utf-8", "replace")
        except struct.error:
            continue
        syms.append((text_base + entryoff, name))
    syms.sort()
    return syms, [a for a, _ in syms]


def find_symbol(syms, suffix: str):
    hits = sorted({a for a, n in syms if n.endswith(suffix)})
    return hits[0] if len(hits) >= 1 else None


# ------------------------------------------------------------------ AOB
def aob_regex(pattern: str):
    buf = b""
    for tok in pattern.split():
        if tok == "??":
            buf += b"."
        else:
            buf += re.escape(bytes([int(tok, 16)]))
    return re.compile(buf, re.DOTALL)


def aob_find(elf: ELF, pattern: str):
    sec = elf.section(".text") or {"off": 0, "size": len(elf.data)}
    start, end = sec["off"], sec["off"] + sec["size"]
    return [m.start() for m in aob_regex(pattern).finditer(elf.data, start, end)]


# ------------------------------------------------------------------ 主流程
def main(argv=None):
    ap = argparse.ArgumentParser(description="Novaix linux/amd64 一键解锁")
    ap.add_argument("input", help="官方原版 novaix 二进制")
    ap.add_argument("-o", "--output", default=None, help="输出路径（默认 <input>.nulled）")
    ap.add_argument("--aob-only", action="store_true", help="忽略符号表，只用 AOB 特征码")
    args = ap.parse_args(argv)

    src = Path(args.input).read_bytes()
    elf = ELF(src)
    data = bytearray(src)
    print(f"[*] 目标: {args.input}  架构: amd64")

    syms, _sorted_addrs = ([], []) if args.aob_only else parse_symbols(elf)
    print(f"[*] gopclntab 符号: {len(syms)} 个（aob-only={args.aob_only}）")

    # ---- 1) 定位两个入口函数 ----
    addrs = {}
    methods = {}
    for key, suffix in (("IsPaid", SYMBOL_SUFFIX["IsPaid"]),
                        ("IsAbnormal", SYMBOL_SUFFIX["IsAbnormal"])):
        a = None if args.aob_only else find_symbol(syms, suffix)
        if a is not None:
            addrs[key] = a
            methods[key] = "symbol"
        else:
            hits = aob_find(elf, AOB_PATTERNS[key])
            if len(hits) != 1:
                raise SystemExit(
                    f"[!] 无法定位 {key}：AOB 命中 {len(hits)} 处，该版本可能改动较大")
            addrs[key] = elf.off_to_va(hits[0])
            methods[key] = "aob"

    for key in ("IsPaid", "IsAbnormal"):
        va = addrs[key]
        off = elf.va_to_off(va)
        if bytes(data[off:off + 4]) != ENTRY_EXPECT:
            raise SystemExit(f"[!] {key} 入口字节与预期不符 @ {va:#x}: "
                             f"{bytes(data[off:off + 4]).hex()}（输入不是官方原版？）")
        data[off:off + len(ENTRY_PATCH[key])] = ENTRY_PATCH[key]
        print(f"[+] 补丁 {key:<13} @ {va:#x} [{methods[key]}]")

    # ---- 2) buildLicenseResponse 无授权信息分支 licensed=true ----
    pat = aob_regex(NIL_BRANCH_PATTERN)
    all_hits = list(pat.finditer(bytes(data), 0, len(data)))
    br = None
    br_va = None if args.aob_only else find_symbol(syms, SYMBOL_SUFFIX["buildLicenseResponse"])
    if br_va is not None:
        fo = elf.va_to_off(br_va)
        fhits = [m for m in all_hits if fo <= m.start() < fo + 0x800]
        if len(fhits) == 1:
            br = fhits[0]
    elif len(all_hits) == 1:
        br = all_hits[0]

    if br is not None:
        imm_off = br.start() + 4
        old = data[imm_off]
        data[imm_off] = 1
        print(f"[+] 补丁 buildLicenseResponse 无授权分支 @ {elf.off_to_va(br.start()):#x} "
              f"(licensed {old} -> 1)")
    else:
        print(f"[*] 无授权信息分支特征命中 {len(all_hits)} 处，跳过（不影响功能解锁）")

    out = args.output or (args.input + ".nulled")
    Path(out).write_bytes(bytes(data))
    try:
        import os
        os.chmod(out, 0o755)
    except OSError:
        pass
    print(f"[*] 已写出: {out}")
    print(f"[*] sha256: {hashlib.sha256(data).hexdigest()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
