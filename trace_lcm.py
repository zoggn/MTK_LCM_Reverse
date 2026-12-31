"""Bounded execution of display callbacks, with isolated memory and synthetic peripherals."""

import struct
from itertools import product
from capstone import Cs, CS_ARCH_ARM, CS_ARCH_ARM64, CS_MODE_ARM, CS_MODE_THUMB
from unicorn import Uc, UcError, UC_MODE_ARM, UC_ARCH_ARM, UC_ARCH_ARM64, UC_HOOK_CODE
import unicorn.arm_const as a32
import unicorn.arm64_const as a64
from images import le


def methods(img, desc, p):
    funcs = {}
    for i, name in enumerate(p["driver"][1:], 1):
        addr = le(img.data, desc["offset"] + i * img.pointer, img.pointer)
        if addr and img.base <= (addr & ~1) < img.base + len(img.data):
            funcs[name] = addr
    return funcs


def disasm(img, address, limit=400):
    code = address & ~1
    engine = Cs(
        CS_ARCH_ARM64 if img.pointer == 8 else CS_ARCH_ARM,
        CS_MODE_THUMB if address & 1 else CS_MODE_ARM,
    )
    i = code - img.base
    return list(engine.disasm(img.data[i : i + limit], code))


class TraceError(Exception):
    pass


class Panel:
    def __init__(self, img, desc, p):
        self.img, self.profile = img, p
        self.fn = methods(img, desc, p)
        self.size = s = img.pointer
        self.arm64 = s == 8
        self.u = u = Uc(UC_ARCH_ARM64 if self.arm64 else UC_ARCH_ARM, UC_MODE_ARM)
        self.pc, self.sp, self.lr, self.r = (
            (
                a64.UC_ARM64_REG_PC,
                a64.UC_ARM64_REG_SP,
                a64.UC_ARM64_REG_LR,
                a64.UC_ARM64_REG_X0,
            )
            if self.arm64
            else (
                a32.UC_ARM_REG_PC,
                a32.UC_ARM_REG_SP,
                a32.UC_ARM_REG_LR,
                a32.UC_ARM_REG_R0,
            )
        )
        if self.arm64:
            u.reg_write(a64.UC_ARM64_REG_CPACR_EL1, 0x300000)
        else:
            u.reg_write(a32.UC_ARM_REG_C1_C0_2, 0xF00000)
            u.reg_write(a32.UC_ARM_REG_FPEXC, 1 << 30)
        start = img.base & ~4095
        end = (img.base + len(img.data) + 0x200000 + 4095) & ~4095
        u.mem_map(start, end - start)
        u.mem_write(img.base, img.data)
        self.heap = h = next(
            x
            for x in (0x18000000, 0x70000000, 0xA0000000)
            if x >= end or x + 0x40000 <= start
        )
        self.stop = h + 0x2000
        self.buf = h + 0x5000
        self.util = h + 0x3000
        u.mem_map(h, 0x40000)
        ret = bytes.fromhex("c0035fd6" if self.arm64 else "1eff2fe1")
        self.traps = {}
        for j, name in enumerate(p["util"]):
            addr = h + 8 * j
            u.mem_write(addr, ret)
            self.traps[addr] = name
            u.mem_write(self.util + j * s, addr.to_bytes(s, "little"))
        u.hook_add(UC_HOOK_CODE, self.trap, begin=h, end=h + 0xFFF)
        for off, name in p["platform"].items():
            addr = img.base + int(off, 0)
            # Per-image helper entries are Thumb. No original bytes on disk are modified.
            self.traps[addr] = name
            u.mem_write(addr, ret if self.arm64 else b"\x70\x47")
            u.hook_add(UC_HOOK_CODE, self.trap, begin=addr, end=addr)
        self.events = []
        self.response = b""
        self.clock_ms = 0
        self.timer_requests = []
        self.call("set_util_funcs", self.util)
        self.initial = u.context_save()

    def trap(self, u, addr, size, _):
        kind = self.traps[addr]

        def arg(i):
            if not self.arm64 and i >= 4:
                return le(u.mem_read(u.reg_read(self.sp) + 4 * (i - 4), 4), 0)
            return u.reg_read(self.r + i)

        def data(ptr, n):
            if not 0 <= n <= 4096:
                raise TraceError("out of range buffer size")
            return bytes(u.mem_read(ptr, n)).hex() if n else ""

        if len(self.events) >= 4096:
            raise TraceError("too many events")
        e = {"op": kind, "lr": hex(u.reg_read(self.lr))}
        ret = 0
        if kind == "log":
            return
        # Use milliseconds as the tick unit on both sides of LK's elapsed
        # time check. Run the original polling loop with a synthetic counter.
        if kind == "timer_ms":
            u.reg_write(self.r, self.clock_ms)
            self.clock_ms = (self.clock_ms + 1) & 0xFFFFFFFF
            return
        if kind == "ms_to_ticks":
            self.timer_requests.append(arg(0))
            return
        if kind in ("pmic_write", "rt5081_update"):
            e["args"] = [arg(i) for i in range(4 if kind == "pmic_write" else 3)]
        elif kind in (
            "set_reset_pin",
            "mdelay",
            "udelay",
            "dsi_write_cmd",
            "set_gpio_lcd_enp_bias",
        ):
            e["value"] = arg(0)
        elif kind in (
            "set_gpio_mode",
            "set_gpio_out",
            "set_gpio_dir",
            "set_gpio_pull_enable",
        ):
            e["args"] = [arg(0), arg(1)]
        elif kind in ("dsi_set_cmdq_V2", "dsi_set_cmdq_V22", "dsi_set_cmdq_V23"):
            j = int(kind != "dsi_set_cmdq_V2")
            e.update(
                cmd=arg(j),
                data=data(arg(j + 2), arg(j + 1) & 255),
                force=arg(j + 3) & 255,
            )
        elif kind in ("dsi_set_cmdq", "dsi_set_cmdq_V11"):
            j = int(kind.endswith("11"))
            n = arg(j + 1)
            if not 1 <= n <= 1024:
                raise TraceError("invalid DSI queue")
            e.update(
                words=list(struct.unpack("<%dI" % n, u.mem_read(arg(j), 4 * n))),
                force=arg(j + 2) & 255,
            )
        elif kind == "dsi_dcs_read_lcm_reg_v2":
            n = arg(2) & 255
            raw = self.response[:n].ljust(n, b"\0")
            self.response = self.response[n:]
            u.mem_write(arg(1), raw)
            e.update(cmd=arg(0) & 255, count=n, synthetic=raw.hex())
            ret = n
        else:
            raise TraceError("unsupported utility " + kind)
        self.events.append(e)
        u.reg_write(self.r, ret)

    def call(self, name, *args):
        u = self.u
        if hasattr(self, "initial"):
            u.context_restore(self.initial)
        u.reg_write(self.sp, self.heap + 0x3FF00)
        u.reg_write(self.lr, self.stop)
        for i, v in enumerate(args):
            u.reg_write(self.r + i, v)
        try:
            u.emu_start(self.fn[name], self.stop, timeout=1500000, count=350000)
        except UcError as exc:
            raise TraceError(f"{name} at {u.reg_read(self.pc):#x}: {exc}") from exc
        if u.reg_read(self.pc) != self.stop:
            raise TraceError(f"{name} limit at {u.reg_read(self.pc):#x}")
        return u.reg_read(self.r) & 0xFFFFFFFF

    def run(self, name, *args, response=b""):
        self.events = []
        self.timer_requests = []
        self.response = response
        result = self.call(name, *args)
        return self.events, result

    def params(self):
        self.u.mem_write(self.buf, b"\0" * 16384)
        self.run("get_params", self.buf)
        raw = bytes(self.u.mem_read(self.buf, self.profile["params_size"]))
        fields = self.profile["fields"]
        values = {k: le(raw, o, n) for k, (o, n) in fields.items()}
        extra = bytearray(raw)
        for o, n in fields.values():
            extra[o : o + n] = bytes(n)
        unknown = {hex(i): v for i, v in enumerate(extra) if v}
        return values, unknown, raw

    def compare(self):
        """Check common byte/word comparisons against the actual code with simulated DSI reads."""
        events, result = self.run("compare_id")
        reads = [x for x in events if "synthetic" in x]
        if not 1 <= len(reads) <= 2 or any(
            not 1 <= r["count"] <= (8 if len(reads) == 1 else 2) for r in reads
        ):
            return events, {"zero_return": result}
        n = sum(r["count"] for r in reads)
        view = disasm(self.img, self.fn["compare_id"], 512)
        pos = int(reads[-1]["lr"], 16) & ~1
        candidates = []
        for ins in view:
            if (
                pos <= ins.address <= pos + 96
                and ins.mnemonic.startswith(("cmp", "sub", "eor", "mov"))
                and "#" in ins.op_str
            ):
                try:
                    v = int(ins.op_str.split("#")[-1], 0)
                except ValueError:
                    continue
                if 0 < v <= 65535:
                    candidates.append(v)
        if result:
            return events, {"zero_return": result}

        # Try the immediate constants in either byte order. Bound the cross
        # product for paired reads. Never infer a mask across diverging reads.
        def options(count):
            if count > 2:
                # Longer DCS responses can carry a two-byte ID at a nonzero offset.
                return list(
                    dict.fromkeys(
                        bytes(start) + v.to_bytes(2, order) + bytes(count - start - 2)
                        for v in candidates
                        for order in ("big", "little")
                        for start in range(count - 1)
                    )
                )[:64]
            return list(
                dict.fromkeys(
                    v.to_bytes(2, order)[:count]
                    for v in candidates
                    for order in ("big", "little")
                )
            )[:12]

        shape = [(r["cmd"], r["count"]) for r in reads]

        def probe(raw):
            trace, ok = self.run("compare_id", response=raw)
            if [(r["cmd"], r["count"]) for r in trace if "synthetic" in r] != shape:
                return None
            return ok

        for parts in product(*(options(r["count"]) for r in reads)):
            raw = b"".join(parts)
            if probe(raw) != 1:
                continue
            mask = bytearray(n)
            for i in range(8 * n):
                variant = bytearray(raw)
                variant[i // 8] ^= 1 << (i % 8)
                answer = probe(bytes(variant))
                if answer not in (0, 1):
                    return events, {"zero_return": result}
                if not answer:
                    mask[i // 8] |= 1 << (i % 8)
            if (
                not any(mask)
                or probe(bytes(x ^ (255 ^ y) for x, y in zip(raw, mask))) != 1
            ):
                continue
            info = dict(value=raw.hex(), mask=mask.hex(), zero_return=result)
            if len(reads) == 1:
                info = {"cmd": reads[0]["cmd"], **info}
            else:
                info["reads"] = [dict(cmd=c, count=k) for c, k in shape]
            return events, info
        return events, {"zero_return": result}
