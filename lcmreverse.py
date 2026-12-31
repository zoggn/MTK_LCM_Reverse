#!/usr/bin/env python3
"""LCM Reverse: local, offline, read-only input. Python 3.10+."""
import argparse, json, sys
from pathlib import Path
from images import load, discover, profile
from trace_lcm import Panel, TraceError, methods, disasm, UcError
from generate import emit, window, clean


def save(path, data):
    path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )


def directory(root, name):
    dst = root / name
    if dst.is_symlink():
        raise ValueError("output symlink")
    dst.mkdir(parents=True, exist_ok=False)
    return dst


def extract(img, desc, p, pname, out):
    fn = methods(img, desc, p)
    report = dict(
        name=desc["name"],
        sha256=img.digest,
        profile=pname,
        descriptor=hex(img.base + desc["offset"]),
        address={k: hex(v) for k, v in fn.items()},
        events={},
        warnings=[],
    )
    report["unhandled_callbacks"] = [
        key
        for key in fn
        if key
        not in {
            "set_util_funcs",
            "get_params",
            "init_power",
            "suspend_power",
            "resume_power",
            "init",
            "suspend",
            "resume",
            "compare_id",
            "update",
            "set_backlight",
            "set_backlight_cmdq",
        }
    ]
    if img.offset is not None:
        report["descriptor_file_offset"] = hex(img.offset + desc["offset"])
    warn = report["warnings"]
    if report["unhandled_callbacks"]:
        warn.append(
            "Unassigned or unhandled callback slots: "
            + ", ".join(report["unhandled_callbacks"])
        )
    if "legacy" in p:
        report["legacy"] = p["legacy"]
        warn.append(
            "Early LK: GPIO and PMIC calls modeled as successful. Verify timing fields, GPIO numbering and board power before porting."
        )
    elif pname == "nt35695b_lk":
        warn.append(
            "NT35695B LK: simulated timer, RT5081 writes modeled as successful. Verify ESD and CLK_HS_POST against the board ABI."
        )
    elif pname != "n1_lk":
        warn.append(
            "ABI assumed from profile. Only utility calls are observed; check direct power calls manually."
        )
    else:
        warn.append(
            "N1 LK profile: masked PMIC/RT5081 helpers are modeled as successful. ESD field names inferred from layout."
        )
    lines = []
    for name, addr in fn.items():
        lines.append(f"\n{name} {addr:#x}")
        for ins in disasm(img, addr, 64):
            lines.append(f"{ins.address:016x}  {ins.mnemonic:9s} {ins.op_str}")
            if (ins.mnemonic, ins.op_str) in [("bx", "lr"), ("ret", "")]:
                break
    (out / "entries.asm").write_text("\n".join(lines), encoding="utf-8")
    try:
        m = Panel(img, desc, p)
        v, unknown, raw = m.params()
        report.update(params=v, unmapped=unknown)
        (out / "params.bin").write_bytes(raw)
        if unknown:
            warn.append(
                "Some nonzero parameter bytes have no mapped fields. See unmapped."
            )
        if (
            v.get("type") != 2
            or not (1 <= v.get("dsi.LANE_NUM", 0) <= 4)
            or not all(1 <= v.get(x, 0) <= 16384 for x in ["width", "height"])
        ):
            raise TraceError("implausible DSI parameters: verify input ABI profile")
        if "legacy" in p and (
            v["dsi.horizontal_active_pixel"] != v["width"]
            or v["dsi.vertical_active_line"] != v["height"]
        ):
            raise TraceError("legacy active area mismatch: check ABI")
        for key in (
            "init_power",
            "suspend_power",
            "resume_power",
            "init",
            "suspend",
            "resume",
            "compare_id",
            "set_backlight",
            "set_backlight_cmdq",
            "update",
        ):
            if key not in fn:
                continue
            try:
                if key == "compare_id":
                    events, idinfo = m.compare()
                    report["id"] = idinfo
                    if "mask" not in idinfo:
                        ins = disasm(img, fn[key], 12)
                        report["constant_id"] = (
                            len(ins) >= 2
                            and ins[0].mnemonic.startswith("mov")
                            and ins[0].op_str.endswith(("#1", "#0"))
                            and ins[1].mnemonic in ("bx", "ret")
                        )
                        if not report["constant_id"]:
                            warn.append("compare_id not resolved")
                elif key in ("set_backlight", "set_backlight_cmdq"):
                    levels = [0, 1, 20, 95, 128, 254, 255]
                    prefix = (0,) if key == "set_backlight_cmdq" else ()
                    traces = [m.run(key, *prefix, l)[0] for l in levels]
                    events = traces[3]
                    flag = "linear_backlight" if prefix else "linear_backlight_direct"
                    report[flag] = len(events) == 1 and all(
                        len(t) == 1
                        and t[0].get("cmd") == 0x51
                        and t[0].get("data") == "%02x" % l
                        and t[0]["op"] == events[0]["op"]
                        and t[0].get("force") == events[0].get("force")
                        for t, l in zip(traces, levels)
                    )
                    if not report[flag]:
                        warn.append("backlight mapping not inferred")
                elif key == "update":
                    # Commit the inference only after all calls finish. The
                    # first update can also turn on the display after sleep-out.
                    standard = True
                    first = None
                    for args in [(0, 0, 1, 1), (3, 47, 500, 200), (259, 342, 310, 517)]:
                        events = m.run(key, *args)[0]
                        expected = [
                            dict(op="dsi_set_cmdq", words=q, force=int(j < 2))
                            for j, q in enumerate(window(*args))
                        ]
                        actual = clean(events)
                        if (
                            args == (0, 0, 1, 1)
                            and len(m.timer_requests) == 1
                            and 0 < m.timer_requests[0] <= 1000
                            and actual
                            == [dict(op="dsi_set_cmdq_V2", cmd=0x29, data="", force=1)]
                            + expected
                            and report["events"].get("init")
                            and report["events"]["init"][-1].get("cmd") == 0x11
                            and clean(report["events"]["init"])
                            == clean(report["events"].get("resume", []))
                        ):
                            first = dict(
                                after_sleep_ms=m.timer_requests[0],
                                args=list(args),
                                events=events,
                            )
                        elif actual != expected or m.timer_requests:
                            standard = False
                    report["window_update"] = standard
                    if standard and first:
                        report["first_update"] = first
                    if not standard:
                        warn.append("non-standard update: inspect events")
                else:
                    events = m.run(key)[0]
                report["events"][key] = events
            except (UcError, TraceError) as e:
                warn.append(f"{key}: {e}")
                report.setdefault("partial_events", {})[key] = m.events
                m = Panel(img, desc, p)
        if "init" not in report["events"]:
            raise TraceError("init incomplete, C suppressed")
        if not report["events"]["init"]:
            warn.append("No init events observed. Check external calls and ABI.")
        if "legacy" in p:
            if not any(e["op"].startswith("dsi_") for e in report["events"]["init"]):
                warn.append(
                    "No DSI writes observed in init. Power, GPIO and delays only."
                )
            if "resume" in report["events"] and not report["events"]["resume"]:
                warn.append(
                    "Empty resume in LK. Verify the kernel wake-up sequence separately."
                )
        emit(out, report)
    except (TraceError, UcError) as e:
        report["error"] = str(e)
    if "first_update" in report:
        save(out / "first_update_trace.json", report["first_update"])
    save(out / "report.json", report)
    for k, ev in report["events"].items():
        save(out / (k + "_trace.json"), ev)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    parser.add_argument(
        "--base", type=lambda s: int(s, 0), help="load VA of the decoded payload"
    )
    parser.add_argument("--arch", choices=["arm32", "arm64"])
    parser.add_argument(
        "--profile",
        default="auto",
        help="auto, n1_lk, nt35695b_lk, lk32, oreo32, oreo64 or trusted profile.json",
    )
    parser.add_argument("-o", "--output", type=Path, default=Path("output"))
    ops = parser.add_mutually_exclusive_group()
    ops.add_argument("--list", action="store_true")
    ops.add_argument("--extract-all", action="store_true")
    ops.add_argument("--extract", metavar="NAME", help="unique name or substring")
    a = parser.parse_args()
    image = load(a.image)
    width = {"arm32": 4, "arm64": 8}.get(a.arch)
    if width and image.pointer and width != image.pointer:
        raise ValueError("architecture contradicts executable header")
    found = discover(image, a.base, width)
    pname, p = profile(image, a.profile, hooks=bool(a.extract or a.extract_all))
    print(f"{image.kind} | ARM{8*image.pointer} | base={image.base:#x} | {pname}")
    for d in found:
        addr = image.base + d["offset"]
        fn = methods(image, d, p)
        print(
            f"{addr:#x}  {d['name']}  get_params={fn['get_params']:#x} init={fn['init']:#x}"
        )
    if not a.extract_all and not a.extract:
        return 0
    if a.extract:
        found = [d for d in found if a.extract.lower() in d["name"].lower()]
        if len(found) != 1:
            raise ValueError("supply a unique panel name")
    if a.output.exists() and any(a.output.iterdir()):
        raise ValueError("use a new or empty output folder")
    a.output.mkdir(exist_ok=True, parents=True)
    summary = dict(
        input=a.image.name,
        sha256=image.digest,
        container=image.kind,
        base=hex(image.base),
        pointer_bytes=image.pointer,
        profile=pname,
        panels=[],
    )
    for d in found:
        folder = d["name"]
        if (a.output / folder).exists():
            folder += "_%x" % d["offset"]
        r = extract(image, d, p, pname, directory(a.output, folder))
        v = r.get("params", {})
        row = dict(
            folder=folder,
            name=d["name"],
            descriptor=r["descriptor"],
            width=v.get("width"),
            height=v.get("height"),
            pll=v.get("dsi.PLL_CLOCK"),
            init_events=len(r["events"].get("init", [])),
            id=r.get("id"),
            error=r.get("error"),
            warnings=r["warnings"],
        )
        summary["panels"].append(row)
        print(
            folder,
            r.get("error")
            or f"{row['width']}x{row['height']} PLL={row['pll'] or 'n/a'}, init={row['init_events']}, id={row['id']}",
        )
        for w in r["warnings"]:
            print("  !", w)
    save(a.output / "index.json", summary)
    from report import render

    render(summary, a.output)
    return 2 if any(e["error"] for e in summary["panels"]) else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError, KeyError) as exc:
        sys.exit("LCM: " + str(exc))
