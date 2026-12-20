#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Keepbay 1.1.0+ Linux (arm64 / amd64) 一键解锁工具 (nulled)。

特点：
  * 不依赖固定文件偏移 —— 更新后函数地址变化也能自动定位：
      1) 首选解析 Go .gopclntab 里的函数符号名（重新编译后依旧有效）；
      2) 符号被改名时，用 AOB 通配字节特征码兜底（arm64/amd64 各一套）。
  * 自动扫描 .rodata 里的默认 LicenseInfo 模板（"free"/4/0 结构），
    把 state 改成 "active"、length=6、licensed=1，不写死任何地址。
  * 自动在 Status 函数体内寻找对 licensedLocked 的调用点并改为直接返回 true
    （冗余加固；函数入口本身也已改为恒真）。

用法：
  python3 keepbay_unlock.py keepbay              # 输出 keepbay.nulled
  python3 keepbay_unlock.py keepbay -o keepbay.unlocked
  python3 keepbay_unlock.py keepbay --aob-only   # 强制只用 AOB 特征码（测试/符号被剥离时）

支持：ELF64 aarch64 / x86-64 Go 二进制。不可识别的架构或版本会明确报错。
"""
import argparse
import hashlib
import re
import struct
import sys
from pathlib import Path

# ---------------------------------------------------------------- AOB 特征码
# 通配符 ?? 表示任意字节。均为"函数入口开始"的特征字节，在 1.1.0 两架构上唯一。
AOB_PATTERNS = {
    "arm64": {
        "Licensed": (
            "90 0b 40 f9 ff 63 30 eb ?? ?? ?? 54 fe 0f 1b f8 fd 83 1f f8 "
            "fd 23 00 d1 ff 23 00 f9 ff bf 00 39 ff bb 00 39 1b 00 80 39 "
            "03 20 03 91 ?? ?? ?? ?? 64 43 62 39 ?? ?? ?? 36 e4 03 40 b2 "
            "65 00 e4 b8 a5 00 04 8b ?? ?? ?? 14 e4 03 40 b2 65 fc 5f 88 "
            "a5 00 04 8b 65 fc 1b 88 ?? ?? ?? b5 e0 2f 00 f9"
        ),
        "licensedLocked": (
            "90 0b 40 f9 ff 63 30 eb ?? ?? ?? 54 fe 0f 1b f8 fd 83 1f f8 "
            "fd 23 00 d1 e3 3b 00 f9 e0 2f 00 f9 e1 1f 00 f9 e3 23 00 f9 "
            "e2 1b 00 f9 04 68 40 f9"
        ),
        "ai.consistent": (
            "90 0b 40 f9 f1 83 02 d1 3f 02 10 eb ?? ?? ?? 54 f4 83 04 d1 "
            "9d fa 3f a9 9f 02 00 91 fd 23 00 d1 e1 9b 00 f9 e2 9f 00 f9 "
            "ff 8b 00 f9 e0 97 00 f9 e3 a3 00 f9"
        ),
        "guard.ok": (
            "90 0b 40 f9 f1 83 02 d1 3f 02 10 eb ?? ?? ?? 54 f4 83 04 d1 "
            "9d fa 3f a9 9f 02 00 91 fd 23 00 d1 ff 8b 00 f9 e0 97 00 f9 "
            "ff 5f 01 39 ff 57 01 39"
        ),
        "Status": (
            "90 0b 40 f9 f1 43 06 d1 3f 02 10 eb ?? ?? ?? 54 f4 43 08 d1 "
            "9d fa 3f a9 9f 02 00 91 fd 23 00 d1 ff 03 01 f9 ff 1f 01 39"
        ),
    },
    "amd64": {
        "Licensed": (
            "49 3b 66 10 0f 86 ?? ?? ?? ?? 55 48 89 e5 48 83 ec 40 66 44 "
            "0f d6 7c 24 38 48 89 44 24 50 c6 44 24 27 00 c6 44 24 26 00 "
            "be 01 00 00 00 f0 0f c1 b0 c8 00 00 00 ff c6 85 f6 7d ??"
        ),
        "licensedLocked": (
            "49 3b 66 10 0f 86 ?? ?? ?? ?? 55 48 89 e5 48 83 ec 38 48 89 "
            "7c 24 60 48 89 44 24 48 48 89 5c 24 28 48 89 7c 24 30 48 89 "
            "4c 24 20 48 8b 90 d0 00 00 00 48 85 d2 75 ?? 31 d2 eb ??"
        ),
        "ai.consistent": (
            "4c 8d a4 24 60 ff ff ff 4d 3b 66 10 0f 86 ?? ?? ?? ?? 55 48 "
            "89 e5 48 81 ec 18 01 00 00 48 89 9c 24 30 01 00 00 48 89 8c "
            "24 38 01 00 00 66 44 0f d6 bc 24 10 01 00 00 48 89 84 24 28 "
            "01 00 00 48 89 bc 24 40 01 00 00 c6 44 24 4f 00 c6 44 24 4d "
            "00 48 85 db 74 ??"
        ),
        "guard.ok": (
            "4c 8d a4 24 60 ff ff ff 4d 3b 66 10 0f 86 ?? ?? ?? ?? 55 48 "
            "89 e5 48 81 ec 18 01 00 00 66 44 0f d6 bc 24 10 01 00 00 48 "
            "89 84 24 28 01 00 00 c6 44 24 4f 00 c6 44 24 4d 00"
        ),
        "Status": (
            "4c 8d a4 24 78 fe ff ff 4d 3b 66 10 0f 86 ?? ?? ?? ?? 55 48 "
            "89 e5 48 81 ec 00 02 00 00 66 44 0f d6 bc 24 f8 01 00 00 48 "
            "89 84 24 28"
        ),
    },
}

# 函数名（gopclntab 全名以 module 前缀开头，用 endswith 匹配）
FUNC_SUFFIX = {
    "Licensed": "internal/license.(*Service).Licensed",
    "licensedLocked": "internal/license.(*Service).licensedLocked",
    "ai.consistent": "internal/ai.(*licenseCheck).consistent",
    "guard.ok": "internal/app.(*licenseGuard).ok",
    "Status": "internal/license.(*Service).Status",
}

# 函数入口补丁字节
ENTRY_PATCH = {
    "arm64": bytes.fromhex("20008052c0035fd6"),  # mov w0,#1 ; ret
    "amd64": bytes.fromhex("b801000000c3"),      # mov eax,1 ; ret
}

ELF_MACHINE = {0xB7: "arm64", 0x3E: "amd64"}


# ---------------------------------------------------------------- ELF 解析
class ELF:
    def __init__(self, data: bytes):
        self.data = data
        if data[:4] != b"\x7fELF" or data[4] != 2:
            raise ValueError("不是 ELF64 文件")
        self.machine = struct.unpack_from("<H", data, 0x12)[0]
        if self.machine not in ELF_MACHINE:
            raise ValueError(f"不支持的 ELF machine: {self.machine:#x}")
        self.arch = ELF_MACHINE[self.machine]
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
                "type": p_type, "flags": p_flags, "off": p_offset, "vaddr": p_vaddr,
                "filesz": p_filesz, "memsz": p_memsz,
            })
        self.sections = {}
        if e_shoff and e_shnum:
            secs = []
            for i in range(e_shnum):
                o = e_shoff + i * e_shentsize
                sh = struct.unpack_from("<IIQQQQIIQQ", data, o)
                secs.append(sh)
            shstr = secs[e_shstrndx]
            for sh in secs:
                nmoff = sh[0]
                p = shstr[4] + nmoff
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


# ---------------------------------------------------------------- gopclntab
def find_text_base(elf: ELF, pclntab_va: int):
    """在 moduledata 中找 text 基址（Go 的 PC 存入的是相对该基址的 offset）。"""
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
    """解析 .gopclntab，返回 [(addr, name), ...] 与按地址排序列表。"""
    sec = elf.section(".gopclntab")
    if not sec or sec["size"] < 0x40:
        return [], []
    d, off = elf.data, sec["off"]
    (magic, pad, min_lc, ptr_size, nfunc, nfiles, text_start,
     fn_off, cu_off, filetab_off, pctab_off, pcln_off) = \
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


def find_symbol(syms, key):
    suffix = FUNC_SUFFIX[key]
    matches = sorted({a for a, n in syms if n.endswith(suffix)})
    if len(matches) == 1:
        return matches[0]
    if len(matches) > 1:
        # 同名多个时取第一个（例如泛型实例的极端情况）
        return matches[0]
    return None


# ---------------------------------------------------------------- AOB 扫描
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
    hits = [m.start() for m in aob_regex(pattern).finditer(elf.data, start, end)]
    return [elf.off_to_va(h) for h in hits]


# ---------------------------------------------------------------- 模板扫描
def find_license_template(elf: ELF):
    """在 .rodata 中找默认 LicenseInfo 模板: {ptr->"free", len=4, ..., licensed=false}"""
    sec = elf.section(".rodata")
    if not sec:
        return None
    d, off, va0, size = elf.data, sec["off"], sec["addr"], sec["size"]
    ro = d[off:off + size]
    cands = set()
    idx = 0
    while True:
        i = ro.find(b"free", idx)
        if i < 0:
            break
        s_va = va0 + i
        pat = struct.pack("<Q", s_va) + struct.pack("<Q", 4)
        j = 0
        while True:
            j = ro.find(pat, j)
            if j < 0:
                break
            if j + 0x18 <= len(ro) and ro[j + 0x10] == 0:
                # 模板后面大多为 0（其余字符串/指针字段为空），用于多候选时排序
                score = sum(1 for b in ro[j + 0x10:j + 0x30] if b == 0)
                if score >= 12:
                    cands.add((j, score))
            j += 1
        idx = i + 1
    if not cands:
        return None
    # 取后段零字节最多的候选；并列取地址靠前的
    cand_set = sorted(cands, key=lambda t: (-t[1], t[0]))
    j = cand_set[0][0]
    return va0 + j, off + j


def find_active_string(elf: ELF):
    sec = elf.section(".rodata")
    if not sec:
        return None
    ro = elf.data[sec["off"]:sec["off"] + sec["size"]]
    i = ro.find(b"active")
    if i < 0:
        return None
    return sec["addr"] + i


# ---------------------------------------------------------------- 调用点扫描
def find_status_end(sorted_addrs, status_addr):
    for a in sorted_addrs:
        if a > status_addr:
            return a
    return status_addr + 0x8000


def find_call_sites(elf: ELF, arch: str, start: int, end: int, target: int):
    d = elf.data
    out = []
    if arch == "arm64":
        for pc in range(start, end, 4):
            o = elf.va_to_off(pc)
            w = struct.unpack_from("<I", d, o)[0]
            if (w & 0xFC000000) == 0x94000000:  # BL
                imm = w & 0x03FFFFFF
                if imm & 0x02000000:
                    imm -= 0x04000000
                if pc + (imm << 2) == target:
                    out.append((pc, 4, "20008052", 0x20008052))
    else:
        for pc in range(start, end):
            o = elf.va_to_off(pc)
            if d[o] == 0xE8:
                rel = struct.unpack_from("<i", d, o + 1)[0]
                if pc + 5 + rel == target:
                    out.append((pc, 5, "b801000000", 0xB801000000))
    return out


# ---------------------------------------------------------------- 主流程
def main(argv=None):
    ap = argparse.ArgumentParser(description="Keepbay 1.1.0+ 一键解锁（nulled）")
    ap.add_argument("input", help="官方原版 keepbay 二进制（arm64 或 amd64）")
    ap.add_argument("-o", "--output", default=None, help="输出路径（默认 <input>.nulled）")
    ap.add_argument("--aob-only", action="store_true", help="忽略符号表，只用 AOB 特征码")
    args = ap.parse_args(argv)

    src = Path(args.input).read_bytes()
    elf = ELF(src)
    arch = elf.arch
    print(f"[*] 目标: {args.input}  架构: {arch}  (ELF machine {elf.machine:#x})")

    data = bytearray(src)
    syms, sorted_addrs = parse_symbols(elf)
    if args.aob_only:
        syms = []
    print(f"[*] gopclntab 符号: {len(syms)} 个（aob-only={args.aob_only}，函数地址表 {len(sorted_addrs)} 项）")

    addr = {}
    method = {}
    for key in FUNC_SUFFIX:
        a = None if args.aob_only else find_symbol(syms, key)
        if a is not None:
            addr[key] = a
            method[key] = "symbol"
            continue
        pat = AOB_PATTERNS[arch][key]
        hits = aob_find(elf, pat)
        if len(hits) != 1:
            raise SystemExit(
                f"[!] 无法定位 {key}：符号未命中，AOB 命中 {len(hits)} 处。"
                f"该版本可能改动较大，请提供样本更新特征码。")
        addr[key] = hits[0]
        method[key] = "aob"
    for key in FUNC_SUFFIX:
        print(f"    {key:<16} {addr[key]:#010x}  [{method[key]}]")

    # 1) 函数入口恒真
    for key in ("Licensed", "licensedLocked", "ai.consistent", "guard.ok"):
        o = elf.va_to_off(addr[key])
        patch = ENTRY_PATCH[arch]
        data[o:o + len(patch)] = patch
        print(f"[+] 补丁 {key} 入口 @ {addr[key]:#x}")

    # 2) Status 内对 licensedLocked 的调用 → 直接返回 true（冗余）
    st = addr.get("Status")
    if st is not None:
        end = find_status_end(sorted_addrs, st) if sorted_addrs else st + 0x8000
        sites = find_call_sites(elf, arch, st, end, addr["licensedLocked"])
        if len(sites) == 1:
            pc, ln, newhex, _ = sites[0]
            o = elf.va_to_off(pc)
            data[o:o + ln] = bytes.fromhex(newhex)
            print(f"[+] 补丁 Status 调用点 @ {pc:#x} -> {newhex}")
        else:
            print(f"[*] Status 内调用点命中 {len(sites)} 处，跳过（入口恒真已足够）")
    else:
        print("[*] 无 Status 符号，跳过调用点补丁（入口恒真已足够）")

    # 3) 默认 LicenseInfo 模板: free → active / licensed=1
    tpl = find_license_template(elf)
    if not tpl:
        raise SystemExit("[!] 未找到默认 LicenseInfo 模板（rodata 中无 ->\"free\"/4 结构）")
    tpl_va, tpl_off = tpl
    act_va = find_active_string(elf)
    if act_va is None:
        raise SystemExit("[!] rodata 中找不到 \"active\" 字符串")
    data[tpl_off:tpl_off + 8] = struct.pack("<Q", act_va)
    data[tpl_off + 8:tpl_off + 16] = struct.pack("<Q", 6)
    data[tpl_off + 0x10] = 1
    print(f"[+] 补丁默认模板 @ {tpl_va:#x}: state -> {act_va:#x} (\"active\"), len=6, licensed=1")

    out = args.output or (args.input + ".nulled")
    Path(out).write_bytes(bytes(data))
    print(f"[*] 已写出: {out}")
    print(f"[*] sha256: {hashlib.sha256(data).hexdigest()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
