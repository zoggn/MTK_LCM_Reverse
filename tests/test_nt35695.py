"""Paired DSI reads, scoped hooks, and optional comparison to a real LK table."""

import os
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from images import Image, discover, le, load, profile
from trace_lcm import Panel
from lcmreverse import extract
from generate import clean, init_table


class UnitTests(unittest.TestCase):
    def test_unrelated_image_never_gets_nt_hooks(self):
        img = Image(bytes(512), "", "raw / LK", 0x48000000, 4, 0)
        self.assertEqual(profile(img, "auto")[1]["platform"], {})
        with self.assertRaises(ValueError):
            profile(img, "nt35695b_lk")

    def test_paired_id(self):
        class Pair:
            img = None
            fn = {"compare_id": 0x801}

            def run(self, name, response=b""):
                data = response.ljust(3, b"\0")
                reads = [
                    dict(cmd=0xA1, count=2, synthetic=data[:2].hex(), lr="0x805"),
                    dict(cmd=0xA2, count=1, synthetic=data[2:].hex(), lr="0x809"),
                ]
                return reads, int(data[0] == 0x37 and data[2] == 0x63)

        ins = [
            SimpleNamespace(address=0x808, mnemonic="cmp", op_str="r0, #0x63"),
            SimpleNamespace(address=0x80C, mnemonic="cmpeq", op_str="r1, #0x37"),
        ]
        with patch("trace_lcm.disasm", return_value=ins):
            _, ident = Panel.compare(Pair())
        self.assertEqual(ident["mask"], "ff00ff")
        self.assertEqual(ident["value"], "370063")
        self.assertEqual(
            ident["reads"], [dict(cmd=0xA1, count=2), dict(cmd=0xA2, count=1)]
        )

    def test_table_preserves_delay(self):
        seq = [dict(op="dsi_set_cmdq_V2", cmd=1, data="00", force=1)] * 256
        seq.insert(42, dict(op="udelay", value=1))
        _, steps = init_table(seq)
        self.assertEqual(
            steps,
            [
                dict(op="send_init_range", start=0, end=42),
                seq[42],
                dict(op="send_init_range", start=42, end=256),
            ],
        )


@unittest.skipUnless(os.environ.get("NT35695_LK"), "set NT35695_LK to the AUO image")
class StockAUO(unittest.TestCase):
    def test_cmd_panel(self):
        img = load(Path(os.environ["NT35695_LK"]))
        (desc,) = discover(img)
        name, p = profile(img, "auto")
        self.assertEqual(
            (img.base, name, desc["offset"]), (0x48000000, "nt35695b_lk", 0x8B64C)
        )
        with tempfile.TemporaryDirectory() as td:
            out = Path(td)
            report = extract(img, desc, p, name, out)
            self.assertNotIn("error", report)
            self.assertNotIn("partial_events", report)
            self.assertTrue((out / (desc["name"] + ".c")).is_file())
            self.assertTrue((out / "first_update_trace.json").is_file())
        v = report["params"]
        self.assertEqual(
            (v["width"], v["height"], v["dsi.PLL_CLOCK"], v["dsi.mode"]),
            (1080, 1920, 420, 0),
        )
        self.assertEqual(report["unmapped"], {})
        self.assertEqual(v["dsi.lcm_esd_check_table[0].cmd"], 0x53)
        self.assertEqual(report["id"]["mask"], "ff00ff")
        self.assertEqual(report["id"]["value"], "f50081")
        self.assertTrue(report["linear_backlight_direct"])
        self.assertTrue(report["window_update"])
        self.assertEqual(report["first_update"]["after_sleep_ms"], 120)
        ev = report["events"]
        self.assertEqual(clean(ev["init"]), clean(ev["resume"]))
        self.assertEqual(len(ev["init"]), 517)
        # Check every table entry directly from the LK, independently of Unicorn.
        expected = []
        for i in range(505):
            off = 0x8B878 + i * 72
            cmd = le(img.data, off)
            n = img.data[off + 4]
            if cmd == 0xFFFB:
                expected.append(dict(op="udelay", value=n))
            else:
                expected.append(
                    dict(
                        op="dsi_set_cmdq_V2",
                        cmd=cmd,
                        data=img.data[off + 5 : off + 5 + n].hex(),
                        force=1,
                    )
                )
        self.assertEqual(clean(ev["init"][-505:]), expected)
        m = Panel(img, desc, p)
        for data, ok in [("f5ff81", 1), ("f40081", 0), ("f50080", 0)]:
            self.assertEqual(m.run("compare_id", response=bytes.fromhex(data))[1], ok)
        for key in ("init", "resume"):
            m.run(key)
            start = m.clock_ms
            self.assertEqual(
                clean(m.run("update", 0, 0, 1, 1)[0]),
                clean(report["first_update"]["events"]),
            )
            self.assertEqual(m.clock_ms - start, 120)
            self.assertEqual(
                clean(m.run("update", 259, 342, 310, 517)[0]), clean(ev["update"])
            )
            self.assertEqual(m.timer_requests, [])


if __name__ == "__main__":
    unittest.main()
