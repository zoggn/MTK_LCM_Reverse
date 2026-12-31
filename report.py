"""Portable offline report with links to the sources beside it."""

from html import escape
import json

CSS = """
:root{color-scheme:light;--ink:#162a39;--green:#006958;--line:#d6e1e5}
*{box-sizing:border-box}body{margin:0;color:var(--ink);font:15px/1.5 system-ui,Arial,sans-serif;background:#f3f6f7}
main{max-width:1080px;margin:36px auto;padding:0 22px 42px}h1,h2,h3,p{margin:0 0 .7em}h1{font-size:clamp(26px,4vw,40px);letter-spacing:-1.6px}
h2{font-size:20px;overflow-wrap:anywhere;letter-spacing:-.4px}h3{font-size:15px;margin:20px 0 8px}
header{padding:24px 0 18px;border-top:5px solid var(--green)}
code,pre,.mono{font:13px/1.6 Consolas,monospace;overflow-wrap:anywhere}pre{white-space:pre-wrap;max-height:460px;overflow:auto;padding:16px;background:#152c3b;color:#e1f7f2}
a{color:var(--green);text-underline-offset:3px}section{padding:24px;margin:24px 0;background:white;border:1px solid var(--line)}
section:target{border-left:4px solid var(--green)}table{border-collapse:collapse;width:100%;text-align:left;font-size:14px}
td,th{padding:9px;border-bottom:1px solid var(--line);vertical-align:top}th{font-weight:600;background:#e8eff1;font-size:12px}
details{border-top:1px solid var(--line);padding:11px 0}summary{cursor:pointer;font-weight:600;color:var(--green)}
.scroll{overflow:auto}.warn{background:#fff3e3;color:#773f0d;padding:12px 16px;font-size:14px}.muted{color:#506977}
.kicker{color:var(--green);font-size:12px;font-weight:bold;letter-spacing:1.6px}
@media(max-width:600px){main{margin:12px auto;padding:0 12px}section{padding:14px}td,th{padding:7px}h2{font-size:17px}}
"""


def table(headers, rows):
    return (
        '<div class="scroll"><table><thead><tr>'
        + "".join("<th>" + h + "</th>" for h in headers)
        + "</tr></thead><tbody>"
        + "".join(
            "<tr>" + "".join("<td>" + str(x) + "</td>" for x in row) + "</tr>"
            for row in rows
        )
        + "</tbody></table></div>"
    )


def event(e):
    if "words" in e:
        return " ".join(f"{n:08X}" for n in e["words"]) + f"  force={e['force']}"
    if "data" in e:
        return (
            f"0x{e['cmd']:02X}   "
            + bytes.fromhex(e["data"]).hex(" ").upper()
            + f"  force={e['force']}"
        )
    if "synthetic" in e:
        return f"0x{e['cmd']:02X}   {e['count']} B   (модель)"
    if "args" in e:
        return ", ".join(hex(n) for n in e["args"])
    return str(e.get("value", ""))


def render(s, out):
    head = f"""<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>LCM Reverse / {escape(s['input'])}</title><style>{CSS}</style><main id="top">
<header><p class="kicker">LCM REVERSE   /   ОТЧЁТ ПО ОБРАЗУ</p>
<h1>{escape(s['input'])} · ARM{s['pointer_bytes']*8}</h1>
<p>База <code>{s['base']}</code>   ·   Указатель {s['pointer_bytes']} Б   ·   Профиль <code>{escape(s['profile'])}</code></p>
<div class="mono muted">SHA-256  {escape(s['sha256'])}</div></header>"""
    rows = []
    cards = []
    for j, row in enumerate(s["panels"]):
        root = out / row["folder"]
        r = json.loads((root / "report.json").read_text(encoding="utf-8"))
        n = escape(r["name"])
        v = r.get("params", {})
        idnum = r.get("id", {})
        text = "н/д"
        if "mask" in idnum:
            parts = []
            pairs = iter(
                zip(bytes.fromhex(idnum["value"]), bytes.fromhex(idnum["mask"]))
            )
            reads = idnum.get("reads") or [
                {"cmd": idnum["cmd"], "count": len(idnum["value"]) // 2}
            ]
            for read in reads:
                values = []
                for _ in range(read["count"]):
                    b, m = next(pairs)
                    values.append(
                        f"{b:02X}"
                        if m == 255
                        else "xx" if not m else f"{b:02X}/{m:02X}"
                    )
                parts.append(f"{read['cmd']:02X} → " + " ".join(values))
            text = "<br>".join(parts)
        rows.append(
            [
                f'<a href="#p{j}">{n.split("_")[0].upper()}</a>',
                row["descriptor"],
                f"{row['width']} × {row['height']}",
                row["pll"] or "—",
                f"<code>{text}</code>",
                row["init_events"],
            ]
        )
        folder = escape(row["folder"])
        cpage = root / (r["name"] + ".c")
        b = [
            f'<section id="p{j}"><h2>{n}</h2><p><a href="{folder}/report.json">JSON</a>   <a href="{folder}/entries.asm">ASM</a>'
        ]
        if cpage.exists():
            b.append(f'   <a href="{folder}/{n}.c">Исходник C</a>')
        b.append('   <a href="#top">К списку</a></p>')
        if "legacy" in r:
            b.append(
                "<details><summary>Таблица LCM_UTIL_FUNCS и функции платы</summary><pre>"
                + escape(json.dumps(r["legacy"], indent=2))
                + "</pre></details>"
            )
        if "error" in r:
            b.append('<p class="warn">' + escape(r["error"]) + "</p>")
        if r.get("unmapped"):
            b.append(
                '<p class="warn">Нераспознанные ненулевые байты LCM_PARAMS   '
                + escape(str(r["unmapped"]))
                + "</p>"
            )
        if v:
            timing = []
            for axis, title in [("horizontal", "H"), ("vertical", "V")]:
                timing.append(
                    [title]
                    + [
                        v.get("dsi." + axis + "_" + suffix, "?")
                        for suffix in (
                            "sync_active",
                            "backporch",
                            "frontporch",
                            "active_pixel" if title == "H" else "active_line",
                        )
                    ]
                )
            b.append(
                table(["Ось", "Sync", "Back porch", "Front porch", "Active"], timing)
            )
            b.append(
                '<p class="muted">DSI mode %s   ·   Lanes %s   ·   PLL_CLOCK %s   ·   ESD enable %s</p>'
                % tuple(
                    v.get("dsi." + key, "?")
                    for key in ["mode", "LANE_NUM", "PLL_CLOCK", "esd_check_enable"]
                )
            )
        b.append(
            "<details><summary>Параметры и адреса</summary><pre>"
            + escape(json.dumps(dict(methods=r["address"], fields=v), indent=2))
            + "</pre></details>"
        )
        traces = dict(r["events"])
        if "first_update" in r:
            first = r["first_update"]
            b.append(
                f'<p>После Sleep Out (0x11) первый update ждёт до истечения {first["after_sleep_ms"]} мс, отправляет Display On (0x29) и задаёт окно. Последующие обновления меняют только окно и запускают запись.</p>'
            )
            traces["first_update"] = first["events"]
            traces["update"] = traces.pop("update")
        for k, events in traces.items():
            if not events:
                continue
            op = " open" if k == "init" and len(events) <= 30 else ""
            b.append(
                f"<details{op}><summary>{escape(k)} · {len(events)}</summary>"
                + table(
                    ["№", "Вызов", "Значение", "LR"],
                    [
                        (
                            i + 1,
                            "<code>" + escape(e["op"]) + "</code>",
                            "<code>" + event(e) + "</code>",
                            e["lr"],
                        )
                        for i, e in enumerate(events)
                    ],
                )
                + "</details>"
            )
        if cpage.exists():
            b.append(
                "<details><summary>Сгенерированный C</summary><pre>"
                + escape(cpage.read_text(encoding="utf-8"))
                + "</pre></details>"
            )
        b += ['<p class="muted">' + escape(w) + "</p>" for w in r["warnings"]]
        cards.append("".join(b) + "</section>")
    content = head + table(
        [
            "Панель",
            "LCM_DRIVER",
            "Разрешение",
            "PLL",
            "Запрос ID → ответ",
            "События init",
        ],
        rows,
    )
    content += '<p class="muted">xx — байт не влияет на результат в проверенных примерах. ID получены подстановкой ответов в эмуляторе. Наличие записи в образе не определяет установленную панель.</p><p class="warn">Исполнение на модели. Вызовы питания, если распознаны, записаны без обращения к железу. Перед переносом проверьте распиновку, питание и ABI. update и подсветка показаны на тестовых значениях.</p>'
    (out / "index.html").write_text(
        content + "".join(cards) + "</main></html>", encoding="utf-8"
    )
