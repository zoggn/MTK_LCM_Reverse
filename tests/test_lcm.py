import gzip, json, os, struct, sys, tempfile, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from images import Image, load, discover, profile
from trace_lcm import Panel
from generate import window, clean


def flat(size):
    base = 0xFFFFFF8008080000 if size == 8 else 0x41000000
    raw = bytearray(4096)
    raw[128 : 128 + len(b"test_dsi_vdo\0")] = b"test_dsi_vdo\0"
    for i in range(6):
        offset = 128 if not i else 0x200 + i * 16 + int(size == 4)
        raw[256 + size * i : 256 + size * (i + 1)] = (base + offset).to_bytes(
            size, "little"
        )
    return bytes(raw), base


class Formats(unittest.TestCase):
    def test_width(self):
        for size in (4, 8):
            d, base = flat(size)
            image = Image(d, "", "raw", None, None, 0)
            (row,) = discover(image)
            self.assertEqual(
                (row["offset"], image.base, image.pointer), (256, base, size)
            )

    def test_boot_gzip(self):
        d, base = flat(8)
        kernel = gzip.compress(d)
        boot = bytearray(4096)
        boot[:8] = b"ANDROID!"
        struct.pack_into("<I", boot, 8, len(kernel))
        struct.pack_into("<I", boot, 40, 3)
        with tempfile.TemporaryDirectory() as td:
            f = Path(td) / "boot.img"
            f.write_bytes(boot + kernel)
            a = load(f)
            self.assertEqual(discover(a)[0]["name"], "test_dsi_vdo")
            self.assertEqual(a.base, base)
            f.write_bytes(boot)
            with self.assertRaises(ValueError):
                load(f)

    def test_decline_false_string(self):
        with self.assertRaises(ValueError):
            discover(Image(b"test_dsi_panel\0" + bytes(64), "", "raw", None, None, 0))

    def test_queue(self):
        self.assertEqual(
            window(3, 47, 500, 200),
            [[342274, 16973866, 246], [342274, 3080235, 246], [2898185]],
        )


@unittest.skipUnless(os.environ.get("N1_LK"), "set N1_LK to the supplied lk.img")
class Stock(unittest.TestCase):
    def test_four_panels(self):
        a = load(Path(os.environ["N1_LK"]))
        panels = discover(a)
        self.assertEqual((a.base, a.pointer, len(panels)), (0x46000000, 4, 4))
        name, p = profile(a, "auto")
        self.assertEqual(name, "n1_lk")
        expected = [
            (1080, 1920, 416, 27, "a100"),
            (1080, 1920, 468, 15, "023c"),
            (720, 1280, 218, 132, "008b"),
            (1080, 1920, 416, 196, "7000"),
        ]
        for desc, (w, h, pll, count, idval) in zip(panels, expected):
            m = Panel(a, desc, p)
            v, rest, _ = m.params()
            self.assertEqual((v["width"], v["height"], v["dsi.PLL_CLOCK"]), (w, h, pll))
            init = clean(m.run("init")[0])
            self.assertEqual(len(init), count)
            self.assertEqual(init, clean(m.run("resume")[0]))
            self.assertEqual(m.compare()[1]["value"], idval)
            if desc["name"].startswith("td4310"):
                self.assertEqual(m.fn["get_params"], 0x46030829)
                self.assertEqual([x["cmd"] for x in init if "cmd" in x], [17, 41])
                self.assertEqual(
                    [x["value"] for x in init if x["op"] == "mdelay"], [10, 20, 150, 20]
                )
                self.assertEqual(m.run("compare_id", response=b"\x02\x3c")[1], 1)
                self.assertEqual(m.run("compare_id", response=b"\x02\x3d")[1], 0)


if __name__ == "__main__":
    unittest.main()
