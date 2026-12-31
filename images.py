"""Little-endian classic MediaTek LCM descriptor discovery. All offsets are bytes."""

import hashlib
import io
import json
import re
import zlib
from pathlib import Path
from dataclasses import dataclass

import legacy_lk

ROOT = Path(__file__).resolve().parent
LIMIT = 192 * 1024**2
NAME = re.compile(
    rb"(?<![a-zA-Z0-9_])[a-zA-Z0-9][a-zA-Z0-9_.+-]{3,95}_dsi(?:_[a-zA-Z0-9_.+-]{1,80})?\x00",
    re.I,
)


def le(buf, off, n=4):
    return int.from_bytes(buf[off : off + n], "little")


@dataclass
class Image:
    data: bytes
    digest: str
    kind: str
    base: int | None
    pointer: int | None
    offset: int | None


def load(path):
    if path.stat().st_size > LIMIT:
        raise ValueError("input exceeds 192 MiB")
    d = path.read_bytes()
    digest = hashlib.sha256(d).hexdigest()
    kind = "raw"
    start = 0
    if d.startswith(b"ANDROID!"):
        n = le(d, 8)
        page = 4096 if le(d, 40) in (3, 4) else le(d, 36)
        if (
            page not in (2048, 4096, 8192, 16384, 32768, 65536)
            or n < 1
            or n + page > len(d)
        ):
            raise ValueError("invalid Android boot header")
        d = d[page : page + n]
        start = page
        kind = "boot"
    if le(d, 0) == 0x58881688:
        n = le(d, 4)
        size = le(d, 52) if le(d, 48) == 0x58891689 else 512
        if size < 512 or n <= 0 or size + n > len(d):
            raise ValueError("invalid MTK partition length")
        kind += " / MTK " + d[8:40].split(b"\0")[0].decode("ascii", "replace")
        start += size
        d = d[size : size + n]
    if d.startswith(b"\x1f\x8b"):
        dec = zlib.decompressobj(31)
        d = dec.decompress(d, LIMIT)
        if not dec.eof:
            raise ValueError("gzip truncated or oversized")
        kind += " / gzip"
        start = None
    if d.startswith(b"\x7fELF"):
        from elftools.elf.elffile import ELFFile

        elf = ELFFile(io.BytesIO(d))
        seg = [
            s for s in elf.iter_segments() if s["p_type"] == "PT_LOAD" and s["p_memsz"]
        ]
        if (
            not seg
            or not elf.little_endian
            or elf["e_machine"] not in ("EM_AARCH64", "EM_ARM")
        ):
            raise ValueError("need a linked little-endian ARM ELF with PT_LOAD")
        base = min(s["p_vaddr"] for s in seg)
        size = max(s["p_vaddr"] + s["p_memsz"] for s in seg) - base
        if size > LIMIT:
            raise ValueError("ELF span exceeds 192 MiB")
        out = bytearray(size)
        for s in seg:
            i = s["p_vaddr"] - base
            if s["p_filesz"] > s["p_memsz"] or s["p_offset"] + s["p_filesz"] > len(d):
                raise ValueError("bad ELF segment")
            out[i : i + s["p_filesz"]] = s.data()
        return Image(bytes(out), digest, kind + " / ELF", base, elf.elfclass // 8, None)
    # The LK reset stub carries linked start/end literals. Validate their span.
    if d[3:4] == b"\xea" and len(d) > 128:
        for slot in (0x74, 0x80):
            base = le(d, slot)
            if le(d, slot + 4) - base != len(d):
                continue
            if slot == 0x80 and (
                le(d, slot - 4) != base + 0x20 or le(d, slot + 8) != base + 0x8C
            ):
                continue
            return Image(d, digest, kind + " / LK", base, 4, start)
    return Image(d, digest, kind, None, 8 if d[56:60] == b"ARM\x64" else None, start)


def discover(image, base=None, width=None):
    """For flat unknown images infer a page-aligned base from name/function tuples."""
    d = image.data
    if base is None:
        base = image.base
    tag = legacy_lk.family(image)
    if tag and base == image.base and width in (None, 4):
        registered = legacy_lk.registry(image, tag)
        if registered:
            return registered
        raise ValueError("legacy LK detected but LCM registry/ABI checks failed")
    widths = [width or image.pointer] if width or image.pointer else [4, 8]
    strings = {m.start(): m[0][:-1].decode() for m in NAME.finditer(d)}
    # Linkers may place an ASCII name directly after printable instruction bytes.
    for off, name in list(strings.items()):
        for skip in range(1, min(9, name.lower().find("_dsi") - 3)):
            strings[off + skip] = name[skip:]
    if not strings:
        raise ValueError("no _dsi panel names found in uncompressed payload")
    groups = {}
    for size in widths:
        if base is not None and (base < 0 or base + len(d) > 1 << (size * 8)):
            continue
        # Search all names in one pass. Only the low 12 bits survive unknown page relocation.
        lows = {}
        for off in strings:
            lows.setdefault(((base or 0) + off) & 4095, []).append(off)
        # Only aligned addresses can be descriptor starts. The low byte is
        # enough to shortlist positions without a large alternation over the image.
        allowed = bytes({k & 255 for k in lows})
        first = b"[" + re.escape(allowed) + b"]"
        for match in re.finditer(first, d[::size]):
            i = match.start() * size
            if i % size or i + 6 * size > len(d):
                continue
            ptr = le(d, i, size)
            if not ptr or ptr & 4095 not in lows:
                continue
            for off in lows[ptr & 4095]:
                origin = ptr - off
                if origin < 0 or (base is not None and origin != base):
                    continue
                words = [le(d, i + j * size, size) for j in range(1, 6)]

                def valid(a):
                    return origin <= (a & ~1) < origin + len(d) and (
                        size == 4 or a % 4 == 0
                    )

                if not all(x and valid(x) for x in words[:3]):
                    continue
                if any(x and not valid(x) for x in words[3:]):
                    continue
                groups.setdefault((origin, size), []).append(
                    dict(name=strings[off], offset=i, name_offset=off)
                )
    if not groups:
        raise ValueError("no valid LCM_DRIVER references. Check --base and --arch")
    best = max(map(len, groups.values()))
    choices = [key for key in groups if len(groups[key]) == best]
    if len(choices) != 1:
        raise ValueError(
            "ambiguous mapping, use --base and --arch: "
            + str([(hex(a), b) for a, b in choices[:8]])
        )
    image.base, image.pointer = choices[0]
    return groups[choices[0]]


def profile(img, choice, *, hooks=True):
    if choice == "auto":
        tag = legacy_lk.family(img)
        if tag:
            return tag + "_lk", legacy_lk.layout(img, tag, hooks=hooks)
        if img.pointer == 4:
            payload = hashlib.sha256(img.data).hexdigest()
            for name in ("n1_lk", "nt35695b_lk"):
                lk = json.loads((ROOT / "profiles" / (name + ".json")).read_text())
                if payload == lk["payload_sha256"]:
                    return name, lk
        choice = "lk32" if img.kind.endswith("/ LK") else "oreo" + str(8 * img.pointer)
    if choice == "lk32":
        if img.pointer != 4:
            raise ValueError("lk32 requires 32-bit pointers")
        layout = json.loads((ROOT / "profiles/n1_lk.json").read_text())
        layout["platform"] = {}
        layout.pop("sha256")
        layout.pop("payload_sha256")
        return choice, layout
    path = (
        Path(choice)
        if choice.endswith(".json")
        else ROOT / "profiles" / (choice + ".json")
    )
    p = json.loads(path.read_text(encoding="utf-8"))
    if img.pointer != p["pointer"]:
        raise ValueError("profile pointer width mismatch")
    if p.get("payload_sha256"):
        matches = hashlib.sha256(img.data).hexdigest() == p["payload_sha256"]
    else:
        matches = not p.get("sha256") or p["sha256"] == img.digest
    if not matches:
        raise ValueError("platform hooks only apply to matching LK payload")
    return path.stem, p
