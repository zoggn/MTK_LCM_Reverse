"""Early Thumb LK builds. Match the ABI and linked tables, not file hashes."""

import re
import struct
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB

# SoC marker, LCM_PARAMS byte count, LCM_UTIL_FUNCS slots, LCM_DRIVER slots.
FAMILIES = {
    "mt6582": (0x218, 20, 20),
    "mt6589": (0x1C4, 19, 15),
    "mt6592": (0x220, 20, 20),
}

# Distinctive Thumb prologues, ending before the first relative call.
PMIC = {
    "mt6582": "2de9f04383b0044601ad0020884691461f4621462b460246",
    "mt6589": "2de9f041044682b000200e4617461d46214601ab0246",
    "mt6592": "f0b5044683b000200e4617461d46214601ab0246",
}
LOG = "0fb400b583b004ab53f8040b19460193"
U32 = struct.Struct("<I")


def family(img):
    if img.pointer != 4 or not img.kind.endswith("/ LK") or len(img.data) > 8 * 1024**2:
        return None
    tags = [
        tag
        for tag in FAMILIES
        if any(
            ("/" + tag + tail).encode() in img.data
            for tail in ("/disp_drv.c", "/lk/disp_drv.c")
        )
    ]
    return tags[0] if len(tags) == 1 else None


def _copies(img, addr, size):
    # Both memcpy(util, src, sizeof util) and memset(params, 0, sizeof params)
    # pass the size in r2. Only trust a move followed by a call/tail branch.
    start = (addr & ~1) - img.base
    code = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
    found = False
    for ins in code.disasm(img.data[start : start + 80], start):
        if ins.mnemonic.startswith("mov") and ins.op_str.startswith("r2, #"):
            found = int(ins.op_str[5:], 0) == size
        if ins.mnemonic in ("bl", "blx", "b.w") and found:
            return True
        if ins.mnemonic == "bx" or ("pop" in ins.mnemonic and "pc" in ins.op_str):
            return False
    return False


def _tables(img, slots, zero):
    """Yield aligned runs of in-image Thumb pointers with specified null slots."""
    base = img.base
    end = base + len(img.data)
    words = struct.Struct("<%dI" % slots)
    for i in range(0, len(img.data) - words.size + 1, 4):
        if not img.data[i] & 1 or not base < U32.unpack_from(img.data, i)[0] < end:
            continue
        row = words.unpack_from(img.data, i)
        if all(
            x == 0 if j in zero else x & 1 and base < x < end for j, x in enumerate(row)
        ):
            yield i, row


def registry(img, tag):
    """Accept complete arrays of descriptor pointers followed by the array length."""
    params, utils, slots = FAMILIES[tag]
    base, d = img.base, img.data
    end = base + len(d)
    fmt = struct.Struct("<%dI" % slots)
    candidates = {}
    for i in range(0, len(d) - fmt.size + 1, 4):
        name = U32.unpack_from(d, i)[0]
        if not base <= name < end or not d[i + 4] & 1:
            continue
        row = fmt.unpack_from(d, i)
        if not all(x and x & 1 and base < x < end for x in row[1:4]):
            continue
        if any(x and not (x & 1 and base < x < end) for x in row[4:]):
            continue
        m = re.match(
            rb"([A-Za-z0-9][A-Za-z0-9_.+-]{3,95})\x00",
            d[name - base : name - base + 97],
        )
        if (
            not m
            or not _copies(img, row[1], utils * 4)
            or not _copies(img, row[2], params)
        ):
            continue
        candidates[base + i] = dict(
            name=m[1].decode(), offset=i, name_offset=name - base
        )
    if not candidates:
        return []
    tables = []
    run = []
    for (x,) in struct.iter_unpack("<I", memoryview(d)[: len(d) & ~3]):
        if x in candidates:
            run.append(x)
        else:
            if run and len(run) == x and len(set(run)) == x:
                tables.append(run)
            run = []
    if not tables:
        return []
    largest = max(tables, key=len)
    if any(t != largest and len(t) == len(largest) for t in tables):
        raise ValueError("multiple legacy LCM registries")
    return [candidates[x] for x in largest]


def _unique(d, pattern):
    sig = bytes.fromhex(pattern)
    pos = d.find(sig)
    if pos < 0 or pos % 2 or d.find(sig, pos + 1) >= 0:
        raise ValueError("unrecognized or ambiguous legacy helper signature")
    return pos


def layout(img, tag, *, hooks=True):
    size, count, slots = FAMILIES[tag]
    old = tag == "mt6589"
    driver = ["name", "set_util_funcs", "get_params", "init", "suspend", "resume"]
    if not old:
        driver += ["init_power", "suspend_power", "resume_power"]
    driver += ["update", "compare_id"]
    driver += [f"unknown_{j}" for j in range(len(driver), slots)]
    util = [f"unknown_{j}" for j in range(count)]
    util[0] = "set_reset_pin"
    for slot, op in [
        (2, "set_gpio_out"),
        (3, "udelay"),
        (4, "mdelay"),
        (9, "dsi_set_cmdq_V2"),
        (10, "dsi_set_cmdq"),
        (15, "dsi_dcs_read_lcm_reg_v2"),
        (17, "set_gpio_mode"),
        (18, "set_gpio_dir"),
        (19, "set_gpio_pull_enable"),
    ]:
        util[slot - int(old)] = op
    platform = {}
    info = dict(soc=tag)
    if hooks:
        zero = {15} if old else {1, 16}
        tables = list(_tables(img, count, zero))
        if len(tables) != 1:
            raise ValueError("missing or ambiguous legacy LCM_UTIL_FUNCS table")
        pos, addresses = tables[0]
        platform = {
            hex(_unique(img.data, PMIC[tag])): "pmic_write",
            hex(_unique(img.data, LOG)): "log",
        }
        for index, op in enumerate(util):
            if op.startswith("set_gpio"):
                platform[hex((addresses[index] & ~1) - img.base)] = op
        if len(platform) != 6:
            raise ValueError("overlapping legacy helper addresses")
        info.update(
            util_table=hex(img.base + pos),
            helpers={
                name: hex(img.base + int(off, 0)) for off, name in platform.items()
            },
        )
    width = 8 if old else 12
    mode = 0xF4 if old else 0x130
    fields = {
        "type": 0,
        "width": width,
        "height": width + 4,
        "dbi.te_mode": width + 0x34,
        "dbi.te_edge_polarity": width + 0x38,
        "dsi.mode": mode,
    }
    for j, name in enumerate(
        (
            "LANE_NUM",
            "data_format.color_order",
            "data_format.trans_seq",
            "data_format.padding",
            "data_format.format",
            "intermediat_buffer_num",
            "PS",
            "word_count",
            "packet_size",
            "vertical_sync_active",
            "vertical_backporch",
            "vertical_frontporch",
            "vertical_active_line",
            "horizontal_sync_active",
            "horizontal_backporch",
            "horizontal_frontporch",
            "horizontal_blanking_pixel",
            "horizontal_active_pixel",
        )
    ):
        fields["dsi." + name] = mode + 0x10 + 4 * j
    if old:
        # MT6589 has no horizontal_blanking_pixel slot before active pixels.
        fields["dsi.horizontal_active_pixel"] = fields.pop(
            "dsi.horizontal_blanking_pixel"
        )
    div = 0x180 if old else 0x1C0
    for j, name in enumerate(("pll_div1", "pll_div2", "fbk_div")):
        fields["dsi." + name] = div + 4 * j
    if not old:
        fields["dsi.pll_select"] = 0x1BC
        fields["dsi.PLL_CLOCK"] = 0x1DC
    return dict(
        pointer=4,
        driver=driver,
        util=util,
        params_size=size,
        fields={k: [v, 4] for k, v in fields.items()},
        platform=platform,
        legacy=info,
    )
