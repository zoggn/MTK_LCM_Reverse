"""Synthetic LK layout checks and optional integration tests on external images."""

import os
import struct
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from images import load, discover, profile
from lcmreverse import extract
from generate import clean
from legacy_lk import LOG, PMIC


def fixture(base=0x81000000):
    raw = bytearray(4096)
    struct.pack_into("<I", raw, 0, 0xEA000007)
    struct.pack_into("<4I", raw, 0x7C, base + 32, base, base + len(raw), base + 0x8C)

    def put(off, value):
        raw[off : off + len(value)] = value

    put(0x100, b"platform/mt6582/disp_drv.c\0")
    put(0x160, b"decoy_dsi\0test_panel\0")
    struct.pack_into(
        "<6I", raw, 0x200, base + 0x16A, base + 0x301, base + 0x321, base + 0x341, 0, 0
    )
    struct.pack_into("<II", raw, 0x260, base + 0x200, 1)
    put(0x300, bytes.fromhex("502200f000f8"))  # movs r2, #80; bl
    put(0x320, bytes.fromhex("4ff4067200f000f8"))  # mov.w r2, #0x218; bl
    put(0x340, bytes.fromhex("7047"))
    put(0x380, bytes.fromhex(LOG))
    put(0x400, bytes.fromhex(PMIC["mt6582"]))
    struct.pack_into(
        "<20I",
        raw,
        0x500,
        *(0 if j in (1, 16) else base + 0x601 + 4 * j for j in range(20))
    )
    return raw


class Registry(unittest.TestCase):
    def image(self, raw):
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp) / "test.bin"
            f.write_bytes(raw)
            return load(f)

    def test_relocated_table(self):
        for base in [0x81000000, 0x87000000]:
            img = self.image(fixture(base))
            self.assertEqual(img.base, base)
            self.assertEqual([x["name"] for x in discover(img)], ["test_panel"])
            tag, p = profile(img, "auto")
            self.assertEqual(tag, "mt6582_lk")
            self.assertEqual(p["legacy"]["helpers"]["pmic_write"], hex(base + 0x400))
            self.assertEqual(p["legacy"]["helpers"]["set_gpio_dir"], hex(base + 0x648))

    def test_reject_bad_count_or_copy(self):
        for i in [0x264, 0x300, 0x322]:
            raw = fixture()
            raw[i] ^= 1
            with self.assertRaises(ValueError):
                discover(self.image(raw))

    def test_duplicate_helper_can_list_but_not_hook(self):
        raw = fixture()
        raw[0x800:0x810] = bytes.fromhex(LOG)
        img = self.image(raw)
        self.assertEqual(len(discover(img)), 1)
        self.assertFalse(profile(img, "auto", hooks=False)[1]["platform"])
        with self.assertRaises(ValueError):
            profile(img, "auto")


@unittest.skipUnless(os.environ.get("LEGACY_LK_DIR"), "external legacy LK fixtures")
class OldImages(unittest.TestCase):
    def test_all(self):
        expected = {
            "lk1": [("ek79030", 65, 41)],
            "lk2": [("ota7290b", 19, 0)],
            "lk5": [("hx8392a", 32, 20), ("otm1281a", 62, 24), ("nt35590", 495, 470)],
            "lk6": [("hx8394", 24, 14), ("nt35590", 495, 470)],
        }
        expected["lk4"] = expected["lk2"]
        expected["lk_dsp"] = expected["lk1"]
        nt = []
        for key, rows in expected.items():
            a = load(Path(os.environ["LEGACY_LK_DIR"]) / (key + ".bin"))
            panels = discover(a)
            tag, p = profile(a, "auto")
            self.assertEqual(len(panels), len(rows))
            for desc, (panel, total, writes) in zip(panels, rows):
                self.assertEqual(desc["name"].split("_")[0], panel)
                with tempfile.TemporaryDirectory() as tmp:
                    r = extract(a, desc, p, tag, Path(tmp))
                    self.assertNotIn("error", r)
                    self.assertNotIn("partial_events", r)
                    self.assertTrue((Path(tmp) / (desc["name"] + ".c")).exists())
                v = r["params"]
                self.assertEqual(
                    v["dsi.horizontal_active_pixel"], 720 if len(rows) > 1 else 480
                )
                self.assertEqual(v["dsi.vertical_active_line"], 1280)
                events = clean(r["events"]["init"])
                self.assertEqual(len(events), total)
                dsi = [e for e in events if e["op"].startswith("dsi_")]
                self.assertEqual(len(dsi), writes)
                if panel == "nt35590":
                    nt.append(dsi)
                if panel == "otm1281a":
                    self.assertEqual(r["id"]["value"], "0000128100")
                    self.assertEqual(r["id"]["mask"], "0000ffff00")
        self.assertEqual(nt[0], nt[1])
