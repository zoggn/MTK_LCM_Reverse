"""Emit a source-level port for classic lcm_drv.h, leaving board wiring explicit."""

import re


def clean(events):
    return [{k: v for k, v in e.items() if k != "lr"} for e in events]


def window(x, y, width, height):
    def q(cmd, start, count):
        end = start + count - 1
        return [
            0x53902,
            cmd | (start >> 8) << 8 | (start & 255) << 16 | (end >> 8) << 24,
            end & 255,
        ]

    return [q(0x2A, x, width), q(0x2B, y, height), [0x2C3909]]


UPDATE = """static void update(unsigned x, unsigned y, unsigned width, unsigned height)
{
    unsigned int x1 = x + width - 1, y1 = y + height - 1;
    unsigned int q[3];
    q[0] = 0x00053902;
    q[1] = 0x2a | (x & 0xff00) | ((x & 255) << 16) | ((x1 >> 8) << 24);
    q[2] = x1 & 255;
    util.dsi_set_cmdq(q, 3, 1);
    q[1] = 0x2b | (y & 0xff00) | ((y & 255) << 16) | ((y1 >> 8) << 24);
    q[2] = y1 & 255;
    util.dsi_set_cmdq(q, 3, 1);
    q[0] = 0x002c3909;
    util.dsi_set_cmdq(q, 1, 0);
}
"""


def init_table(events):
    """Compact long V2 tables without reordering delays or assuming a fixed stride."""
    seq = [e for e in events if e["op"] == "dsi_set_cmdq_V2"]
    if len(seq) < 256 or any(e["cmd"] > 255 for e in seq):
        return [], events
    length = max(1, max(len(e["data"]) // 2 for e in seq))
    lines = [
        "static struct {",
        "    unsigned char cmd, count, force;",
        f"    unsigned char data[{length}];",
        "} init_cmds[] = {",
    ]
    for e in seq:
        payload = bytes.fromhex(e["data"])
        data = ", ".join(f"0x{v:02x}" for v in payload) or "0"
        lines.append(
            f"    {{ 0x{e['cmd']:02x}, {len(payload)}, {e['force']}, {{ {data} }} }},"
        )
    lines += [
        "};",
        "",
        "static void send_init_range(unsigned start, unsigned end)",
        "{",
        "    unsigned i;",
        "    for (i = start; i < end; ++i)",
        "        util.dsi_set_cmdq_V2(init_cmds[i].cmd, init_cmds[i].count,",
        "                             init_cmds[i].data, init_cmds[i].force);",
        "}",
        "",
    ]
    steps = []
    pos = 0
    for e in events:
        if e["op"] != "dsi_set_cmdq_V2":
            steps.append(e)
            continue
        if not steps or steps[-1]["op"] != "send_init_range":
            steps.append(dict(op="send_init_range", start=pos))
        pos += 1
        steps[-1]["end"] = pos
    return lines, steps


def emit(out, r):
    name = r["name"]
    symbol = re.sub("[^a-zA-Z0-9_]", "_", name)
    if symbol[0].isdigit():
        symbol = "panel_" + symbol
    if not symbol.endswith("_lcm_drv"):
        symbol += "_lcm_drv"
    r["symbol"] = symbol
    ev = r["events"]
    lines = [
        "/* Reconstructed LCM for " + name + " (trace-based port).",
        " * Review board power, control flow and ESD settings before integration.",
        " * Image SHA-256 " + r["sha256"] + " */",
        '#include "lcm_drv.h"',
        "#ifdef BUILD_LK",
        "#include <string.h>",
        "#else",
        "#include <linux/string.h>",
        "#endif",
    ]
    ops = {e["op"] for events in ev.values() for e in events}
    delayed = r.get("first_update")
    if ops.intersection({"rt5081_update", "pmic_write"}) or delayed:
        lines.append('#include "panel_board.h"')
        board = ["#pragma once"]
        if "pmic_write" in ops and "rt5081_update" in ops:
            board += [
                """/* Provide both hooks in the board port. No silent no-op fallback.
 * pmic: new = (old & ~(mask << shift)) | (value << shift)
 * rt5081: new = (old & ~mask) | value
 * Supply the power operations in the order recorded in the LK.
 */
void panel_pmic_write(unsigned reg, unsigned value, unsigned mask, unsigned shift);"""
            ]
        elif "rt5081_update" in ops:
            board += ["/* RT5081 masked update: new = (old & ~mask) | value. */"]
        elif "pmic_write" in ops:
            board += [
                "/* Masked PMIC update. See the original board power sequence. */",
                "void panel_pmic_write(unsigned reg, unsigned value, unsigned mask, unsigned shift);",
            ]
        if "rt5081_update" in ops:
            board += [
                "void panel_rt5081_update(unsigned reg, unsigned value, unsigned mask);"
            ]
        if delayed:
            board += [
                "/* Monotonic milliseconds modulo 2^32. */",
                "unsigned panel_time_ms(void);",
            ]
        (out / "panel_board.h").write_text("\n".join(board) + "\n", encoding="utf-8")
    lines += [
        "",
        "static LCM_UTIL_FUNCS util;",
        "",
        "static void set_util_funcs(const LCM_UTIL_FUNCS *f)",
        "{",
        "    util = *f;",
        "}",
        "",
        "static void get_params(LCM_PARAMS *p)",
        "{",
        "    memset(p, 0, sizeof(*p));",
    ]
    for k, v in r["params"].items():
        if not re.fullmatch(r"[A-Za-z_][A-Za-z_0-9.\[\]]*", k):
            raise ValueError("bad field name")
        if v or k in ("dsi.esd_check_enable", "dsi.customization_esd_check_enable"):
            token = hex(v) if ("table" in k and "count" not in k) else str(v)
            lines.append(f"    p->{k} = {token};")
    for k, v in r["unmapped"].items():
        lines.append(f"    /* TODO: unmapped source byte {k} = {v:#x}. */")
    lines += ["}", ""]
    if delayed:
        lines += ["static unsigned sleep_out_ms;", "static int display_on_pending;", ""]
    bindings = ["set_util_funcs", "get_params"]
    ident = r.get("id", {})
    for method in [
        "init_power",
        "suspend_power",
        "resume_power",
        "init",
        "suspend",
        "resume",
        "compare_id",
        "set_backlight",
        "set_backlight_cmdq",
    ]:
        if method not in ev:
            continue
        events = ev[method]
        compare = method == "compare_id"
        cmdq = method == "set_backlight_cmdq"
        bl = cmdq or method == "set_backlight"
        if bl and not r.get("linear_backlight" if cmdq else "linear_backlight_direct"):
            continue
        if compare and "mask" not in ident and not r.get("constant_id"):
            continue
        if not compare and any("synthetic" in e for e in events):
            r["warnings"].append(method + ": DSI read-dependent sequence, no C emitted")
            continue
        if any(e["op"] == "dsi_set_cmdq_V23" for e in events):
            r["warnings"].append(method + ": V23 needs manual port")
            continue
        if method == "init":
            table, events = init_table(events)
            lines += table
        bindings.append(method)
        ret = "unsigned int" if compare else "void"
        args = (
            "void *handle, unsigned int level"
            if cmdq
            else "unsigned int level" if bl else "void"
        )
        lines += [f"static {ret} {method}({args})", "{"]
        if compare and "mask" in ident:
            lines.append(f"    unsigned char id[{len(ident['mask'])//2}] = {{0}};")
        if cmdq:
            lines.append("    (void)handle;")
        if (
            method == "resume"
            and "init" in bindings
            and clean(events) == clean(ev["init"])
        ):
            lines += ["    init();", "}", ""]
            continue
        if not events and not compare:
            lines.append(
                "    /* No observed utility calls. Check direct platform calls separately. */"
            )
        offset = 0
        for e in events:
            op = e["op"]
            if op == "send_init_range":
                lines.append(f"    send_init_range({e['start']}, {e['end']});")
            elif op in ("dsi_set_cmdq_V2", "dsi_set_cmdq_V22"):
                b = bytes.fromhex(e["data"])
                payload = ", ".join(f"0x{v:02x}" for v in b) or "0"
                if bl:
                    payload = "(unsigned char)level"
                handle = (
                    ("handle, " if cmdq else "NULL, ") if op.endswith("V22") else ""
                )
                lines += [
                    "    {",
                    "        unsigned char data[] = { " + payload + " };",
                    f"        util.{op}({handle}0x{e['cmd']:02x}, {len(b)}, data, {e['force']});",
                    "    }",
                ]
            elif op in ("dsi_set_cmdq", "dsi_set_cmdq_V11"):
                words = ", ".join("0x%08x" % v for v in e["words"])
                prefix = "NULL, " if op.endswith("V11") else ""
                lines += [
                    "    {",
                    "        unsigned int q[] = { " + words + " };",
                    f"        util.{op}({prefix}q, {len(e['words'])}, {e['force']});",
                    "    }",
                ]
            elif op == "dsi_dcs_read_lcm_reg_v2":
                if "reads" in ident:
                    lines.append(
                        f"    util.{op}(0x{e['cmd']:02x}, id + {offset}, {e['count']});"
                    )
                    offset += e["count"]
                else:
                    lines.append(f"    util.{op}(0x{e['cmd']:02x}, id, sizeof(id));")
            elif "args" in e:
                prefix = "panel_" if op in ("rt5081_update", "pmic_write") else "util."
                lines.append(
                    "    "
                    + prefix
                    + op
                    + "("
                    + ", ".join(hex(x) for x in e["args"])
                    + ");"
                )
            else:
                lines.append(f"    util.{op}({e['value']});")
        if delayed and method == "init":
            lines += [
                "    sleep_out_ms = panel_time_ms();",
                "    display_on_pending = 1;",
            ]
        if compare:
            if "mask" in ident:
                terms = [
                    f"(id[{i}] & 0x{m:02x}) == 0x{v&m:02x}"
                    for i, (v, m) in enumerate(
                        zip(bytes.fromhex(ident["value"]), bytes.fromhex(ident["mask"]))
                    )
                    if m
                ]
                lines.append("    return " + " && ".join(terms) + ";")
            else:
                lines.append("    return %d;" % ident["zero_return"])
        lines += ["}", ""]
    if r.get("window_update"):
        code = UPDATE
        if delayed:
            wait = delayed["after_sleep_ms"]
            prelude = f"""    if (display_on_pending) {{
        unsigned char dummy = 0;
        unsigned elapsed = panel_time_ms() - sleep_out_ms;
        if (elapsed < {wait}u)
            util.mdelay({wait}u - elapsed);
        util.dsi_set_cmdq_V2(0x29, 0, &dummy, 1);
        display_on_pending = 0;
    }}
"""
            code = code.replace("    q[0] =", prelude + "    q[0] =", 1)
        lines.append(code)
        bindings.append("update")
    lines += ["LCM_DRIVER " + symbol + " = {", '    .name = "' + name + '",']
    lines += ["    ." + key + " = " + key + "," for key in bindings] + ["};", ""]
    r["generated_callbacks"] = bindings
    (out / (name + ".c")).write_text("\n".join(lines), encoding="utf-8")
    (out / "Makefile").write_text("obj-y += " + name + ".o\n", encoding="utf-8")
