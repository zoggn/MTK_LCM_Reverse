"""Recompile extracted panel C with the actual Oreo header and compare events to LK."""

from pathlib import Path
import tempfile, sys, json, re, subprocess

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from images import load, profile, discover
from trace_lcm import Panel
from generate import clean
from elftools.elf.elffile import ELFFile

LINK = """SECTIONS {
 . = BASE;
 .text : { *(.text .text.*) }
 .rodata : { *(.rodata*) }
 .data : { *(.data .data.*) }
 .bss : { *(.bss .bss.*) }
 /DISCARD/ : { *(.ARM.exidx*) *(.comment*) *(.eh_frame*) }
}"""
SUPPORT = """/* Model only. These functions are intercepted in emulation. */
void panel_pmic_write(unsigned a,unsigned b,unsigned c,unsigned d) {}
void panel_rt5081_update(unsigned a,unsigned b,unsigned c) {}
unsigned panel_time_ms(void) { return 0; }
void *memcpy(void *d,const void*s,__SIZE_TYPE__ n){
 volatile unsigned char*a=d;const unsigned char*b=s;while(n--)*a++=*b++;return d;}
void *memset(void*d,int k,__SIZE_TYPE__ n){
 volatile unsigned char*a=d;while(n--)*a++=k;return d;}
"""


def build(temp, src, arch, base, entry):
    (temp / "link.ld").write_text(LINK.replace("BASE", hex(base)))
    cc = [
        "zig",
        "cc",
        "-I",
        str(temp),
        "-target",
        arch + "-freestanding-none",
        "-ffreestanding",
        "-fno-stack-protector",
        "-fno-sanitize=all",
        "-fno-pic",
        "-Os",
        "-c",
    ]
    for unit, key in [(src, "panel"), (temp / "support.c", "stub")]:
        subprocess.run(cc + [str(unit), "-o", str(temp / (key + ".o"))], check=True)
    subprocess.run(
        [
            "zig",
            "ld.lld",
            "-e",
            entry,
            "-T",
            "link.ld",
            "panel.o",
            "stub.o",
            "-o",
            "check.elf",
        ],
        cwd=temp,
        check=True,
    )
    path = temp / "check.elf"
    img = load(path)
    p = profile(img, "auto")[1]
    with path.open("rb") as stream:
        tab = ELFFile(stream).get_section_by_name(".symtab")
        # Known test link symbol, including legacy names without "_dsi".
        symbol = tab.get_symbol_by_name(entry)[0]
        desc = dict(offset=symbol["st_value"] - img.base)
        if "_dsi" in entry:
            (found,) = discover(img)
            assert found["offset"] == desc["offset"]
        for op in ["pmic_write", "rt5081_update", "time_ms"]:
            sym = tab.get_symbol_by_name("panel_" + op)[0]
            p["platform"][hex((sym["st_value"] & ~1) - base)] = (
                "timer_ms" if op == "time_ms" else op
            )
    return Panel(img, desc, p)


def check(folder, header):
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        (t / "support.c").write_text(SUPPORT)
        # Standalone compilation of declarations only, no kernel runtime.
        (t / "lcm_drv.h").write_text(
            re.sub(
                r"^\s*#include[^\n]*",
                "",
                header.read_text(encoding="utf-8"),
                flags=re.M,
            )
        )
        (t / "linux").mkdir()
        (t / "linux/string.h").write_text(
            "#define memset __builtin_memset\n#define NULL ((void*)0)\n"
        )
        rows = json.loads((folder / "index.json").read_text())["panels"]
        assert rows, "no panels to verify"
        for row in rows:
            directory = folder / row["folder"]
            src = directory / (row["name"] + ".c")
            r = json.loads((directory / "report.json").read_text())
            for arch, base in [("thumb", 0x46000000), ("aarch64", 0xFFFFFF8008080000)]:
                m = build(t, src, arch, base, r["symbol"])
                values, extra, _ = m.params()
                for key, val in r["params"].items():
                    assert values[key] == val, (key, values[key], val)
                for key, ev in r["events"].items():
                    args = {
                        "update": (259, 342, 310, 517),
                        "set_backlight_cmdq": (0, 95),
                        "set_backlight": (95,),
                    }.get(key, ())
                    if key == "update" and "first_update" in r:
                        first = r["first_update"]
                        # Simulated timer advances one millisecond per read.
                        for elapsed in (1, 49, 120, 200):
                            m.run("resume")
                            m.clock_ms += elapsed - 1
                            first_events = clean(m.run(key, *first["args"])[0])
                            delay = first["after_sleep_ms"] - elapsed
                            prefix = (
                                [dict(op="mdelay", value=delay)] if delay > 0 else []
                            )
                            assert first_events == prefix + clean(first["events"]), (
                                elapsed,
                                first_events,
                            )
                            assert clean(m.run(key, *args)[0]) == clean(ev)
                    cmp = m.run(key, *args)[0]
                    assert clean(ev) == clean(cmp), (key, clean(ev)[:3], clean(cmp)[:3])
                if "id" not in r:
                    assert "compare_id" not in m.fn and "compare_id" not in r["address"]
                    print(
                        "OK",
                        arch,
                        row["name"],
                        len(r["events"]),
                        "traces, mapped fields, no ID callback",
                    )
                    continue
                val = bytes.fromhex(r["id"]["value"])
                assert m.run("compare_id", response=val)[1] == 1
                assert m.run("compare_id", response=bytes(len(val)))[1] == 0
                if "reads" in r["id"] or len(val) > 2:
                    for i, mask in enumerate(bytes.fromhex(r["id"]["mask"])):
                        variant = bytearray(val)
                        variant[i] ^= 255
                        assert m.run("compare_id", response=bytes(variant))[1] == int(
                            mask == 0
                        )
                print(
                    "OK",
                    arch,
                    row["name"],
                    len(r["events"]),
                    "traces, mapped fields and ID match/mismatch",
                )


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Usage: python tools/roundtrip.py results /path/to/oreo/lcm_drv.h")
    check(Path(sys.argv[1]).resolve(), Path(sys.argv[2]))
