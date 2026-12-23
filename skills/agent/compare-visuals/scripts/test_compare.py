import io
import subprocess
import tempfile
import json
import math
import sys
import unittest
from importlib.util import find_spec
from pathlib import Path
from unittest.mock import patch

from PIL import Image

import compare


diagnostics = unittest.skipUnless(
    find_spec("numpy") and find_spec("skimage"), "needs numpy and scikit-image"
)


def encoded(image, fmt, **options):
    data = io.BytesIO()
    data.name = "fixture"
    image.save(data, fmt, **options)
    return compare.load(data)


def cli(*options, cells=None, inputs=None):
    """Exercise the CLI without writing evidence files."""
    if inputs is None:
        a = Image.new("RGB", (12, 11), "black")
        b = a.copy()
        b.putpixel((11, 10), (255, 255, 255))
        inputs = [encoded(a, "PNG"), encoded(b, "PNG")]
    save = Image.Image.save

    def save_memory(image, dest, *args, **kwargs):
        if isinstance(dest, io.BytesIO):
            save(image, dest, *args, **kwargs)

    with (
        patch.object(sys, "argv", ["compare.py", "a", "b", "out", *options]),
        patch.object(compare, "load", side_effect=inputs),
        patch.object(Path, "read_text", return_value=cells),
        patch.object(Path, "mkdir"),
        patch.object(Image.Image, "save", save_memory),
        patch.object(Path, "write_text") as write,
    ):
        compare.main()
        return json.loads(write.call_args.args[0])


class CompareTests(unittest.TestCase):
    def test_profile_uses_weighted_luma_for_equal_rgb_sums(self):
        inputs = [encoded(Image.new("RGB", (2, 1), color), "PNG") for color in ("red", "lime")]
        profile = cli("--pixel-diff", "--profile-y", "0", inputs=inputs)["profiles"]["y"]
        self.assertEqual(profile["a_luma"], [76.24, 76.24])
        self.assertEqual(profile["b_luma"], [149.69, 149.69])

    def test_alpha_changes_survive_identical_matte_in_each_cell(self):
        a = Image.new("RGBA", (12, 11), (128, 128, 128, 0))
        b = a.copy()
        b.paste((128, 128, 128, 255), (6, 0, 12, 11))
        b.putpixel((0, 0), (128, 128, 128, 3))
        cells = [{"label": "left", "box": [0, 0, 6, 11]}, {"label": "right", "box": [6, 0, 6, 11]}]
        diff = cli("--pixel-diff", "--cells", "cells.json", cells=json.dumps(cells),
                   inputs=[encoded(a, "PNG"), encoded(b, "PNG")])["pixel_diff"]
        self.assertEqual(diff["changed_alpha_pixels"], 66)
        self.assertEqual([cell["over32_count"] for cell in diff["cells"]], [0, 0])
        self.assertEqual([cell["changed_alpha_pixels"] for cell in diff["cells"]], [0, 66])

    def test_entry_point_rejects_overwrite_and_locates_shifted_line(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            a, b = root / "compare.png", root / "candidate.png"
            for path, x in ((a, 10), (b, 11)):
                image = Image.new("RGB", (32, 24))
                image.paste("white", (x, 2, x+1, 22))
                image.save(path)
            command = [sys.executable, compare.__file__, str(a), str(b)]
            before = a.read_bytes()
            blocked = subprocess.run([*command, work, "--pixel-diff"], capture_output=True)
            self.assertIn(b"overwrite", blocked.stderr)
            self.assertEqual(before, a.read_bytes())
            out = root / "proof"
            subprocess.run([*command, str(out), "--pixel-diff"], capture_output=True, check=True)
            diff = json.loads((out / "comparison.json").read_text())["pixel_diff"]
            self.assertEqual(diff["bounds"], [10, 2, 12, 22])
            self.assertEqual(diff["changed_pixels"], 40)

    def test_invalid_cells_fail_before_output(self):
        valid = {"label": "A", "box": [0, 0, 2, 2]}
        bad = [
            "", "[", "null", "{}", "[]", "[1]", "[{}]",
            '[{"label":"A","label":"B","box":[0,0,2,2]}]',
            json.dumps([dict(valid, typo=0)]),
            json.dumps([valid, dict(valid, label="B")]),
            json.dumps([valid, dict(valid, box=[0, 0, 1, 1])]),
            json.dumps([valid, {"label": " A ", "box": [1, 1, 1, 1]}]),
        ]
        bad.extend(json.dumps([dict(valid, label=v)]) for v in ("", " ", 3, None, "A\nB"))
        bad.extend(json.dumps([dict(valid, box=v)]) for v in (
            None, "0011", [], [0, 0, 1], [0, 0, 1, 1, 1], [False, 0, 1, 1],
            [0, 0, 1.0, 1], [0, 0, "1", 1], [-1, 0, 1, 1], [0, -1, 1, 1],
            [0, 0, 0, 1], [0, 0, 1, -1], [1, 0, 12, 1], [0, 1, 1, 11],
        ))
        for raw in bad:
            with self.subTest(raw=raw), patch("sys.stderr", new_callable=io.StringIO) as err:
                with patch.object(compare, "flatten", side_effect=AssertionError), self.assertRaises(SystemExit) as ex:
                    cli("--pixel-diff", "--cells", "cells.json", cells=raw)
                self.assertEqual(ex.exception.code, 2)
                self.assertIn("error: --cells", err.getvalue())

    def test_cli_rejects_outside_crop_and_invalid_flags(self):
        for options, message in (
            (("--cells", "c"), "require --pixel-diff"),
            (("--diagnostics",), "require --pixel-diff"),
            (("--profile-x", "1"), "require --pixel-diff"),
            (("--pixel-diff", "--profile-y", "11"), "outside comparison area"),
            (("--pixel-diff", "--de-threshold", "NaN"), "must be finite"),
            (("--pixel-diff", "--cells", "c", "--crop-a", "1,0,11,11", "--align-to-a"), "out-of-bounds"),
        ):
            with self.subTest(options=options), patch("sys.stderr", new_callable=io.StringIO) as err:
                with self.assertRaises(SystemExit):
                    cli(*options, cells='[{"label":"edge","box":[11,0,1,1]}]')
                self.assertIn(message, err.getvalue())

    def test_default_without_scientific_packages(self):
        with patch.dict(sys.modules, numpy=None, skimage=None):
            self.assertNotIn("pixel_diff", cli())
            cells = cli("--pixel-diff")["pixel_diff"]["cells"]
            self.assertEqual(cells, [{
                "label": "Widget (12x11)", "box": [0, 0, 12, 11], "mean": 1.93,
                "p95": 0, "max": 255, "over32_count": 1, "over32_pct": 0.76,
                "changed_alpha_pixels": 0,
            }])
            with patch("sys.stderr", new_callable=io.StringIO) as err, self.assertRaises(SystemExit):
                cli("--pixel-diff", "--diagnostics")
            self.assertIn("numpy and scikit-image", err.getvalue())

    def test_invalid_crops(self):
        a = Image.new("RGB", (1, 1))
        for b in (a.convert("RGBA"), Image.new("RGB", (1, 2))):
            with self.assertRaises(ValueError):
                compare.cell_metrics(a, b)
        empty = Image.new("RGB", (0, 1))
        with self.assertRaises(ValueError):
            compare.cell_metrics(empty, empty)

    @diagnostics
    def test_strict_count_and_narrow_color(self):
        a = Image.new("RGB", (3, 1))
        b = a.copy()
        b.putdata([(96, 0, 0), (0, 97, 0), (32, 32, 32)])
        m = compare.cell_metrics(a, b)
        self.assertIs(type(m["over32_count"]), int)
        self.assertEqual((m["over32_count"], m["over32_pct"]), (1, 33.33))
        self.assertIsNone(m["ssim"])
        self.assertGreater(m["de00_p95"], m["de00_mean"])
        json.dumps(m, allow_nan=False)

    @diagnostics
    def test_cli_overlap_and_single_pixel(self):
        specs = [{"label": "all", "box": [0, 0, 12, 11]}, {"label": "$", "box": [11, 10, 1, 1]}]
        report = cli("--pixel-diff", "--cells", "cells.json", "--diagnostics", cells=json.dumps(specs))
        large, small = report["pixel_diff"]["cells"]
        self.assertEqual(large, cli("--pixel-diff", "--diagnostics")["pixel_diff"]["cells"][0] | specs[0])
        self.assertIsNone(small["ssim"])
        self.assertIsNone(small["jpeg_control_count"])
        self.assertEqual(small["over32_count"], 1)
        self.assertAlmostEqual(small["de00_mean"], 100, places=3)
        self.assertEqual(small["de00_p95"], small["de00_mean"])

    @diagnostics
    def test_jpeg_control_uses_whole_image_before_cropping(self):
        image = Image.new("RGB", (32, 16))
        image.putdata([(255, 0, 0) if i % 3 else (0, 255, 0) for i in range(512)])
        dev = image.copy()
        dev.paste("white", (16, 0, 32, 16))
        inputs = [encoded(image, "PNG"), encoded(dev, "JPEG", quality=37, subsampling=1)]
        specs = [{"label": "same", "box": [3, 2, 11, 11]}, {"label": "changed", "box": [18, 2, 11, 11]}]
        with patch.object(compare, "jpeg_control", wraps=compare.jpeg_control) as control:
            cells = cli("--pixel-diff", "--diagnostics", "--cells", "c", cells=json.dumps(specs),
                        inputs=inputs)["pixel_diff"]["cells"]
            control.assert_called_once()
        self.assertGreater(cells[0]["over32_count"], 0)
        self.assertEqual([c["jpeg_control_count"] for c in cells], [0, 121])
        full = cli("--pixel-diff", "--diagnostics", inputs=inputs)["pixel_diff"]["cells"][0]
        self.assertGreater(full["jpeg_control_count"], 0)
        raw = cli("--pixel-diff", inputs=inputs)["pixel_diff"]["cells"][0]
        self.assertTrue(raw.items() <= full.items())

    def test_jpeg_control_never_substitutes_encoder_defaults(self):
        image = Image.new("RGB", (12, 11))
        tables, sampling, layers = encoded(image, "JPEG")[3]
        self.assertIsNone(compare.jpeg_control(image, ({}, sampling, layers)))
        self.assertIsNone(compare.jpeg_control(image, (tables, -1, layers)))
        self.assertIsNone(compare.jpeg_control(image, ({0: tables[0]}, sampling, layers)))

    @diagnostics
    def test_jpeg_control_requires_original_png_and_reusable_jpeg(self):
        image = Image.new("RGB", (12, 11))
        png, jpeg = encoded(image, "PNG"), encoded(image, "JPEG")
        exif = Image.Exif()
        exif[274] = 3
        for a, b, flags in (
            (jpeg, jpeg, ()),
            (png, encoded(image.convert("L"), "JPEG"), ()),
            (png, encoded(image, "JPEG", exif=exif), ()),
            (encoded(image, "PNG", exif=exif), jpeg, ()),
            (png, encoded(image.resize((15, 11)), "JPEG"), ("--align-to-a",)),
            (png, jpeg, ("--crop-a", "1,0,11,11", "--crop-b", "1,0,11,11")),
        ):
            with self.subTest(flags=flags, a=a[2], b=b[2]):
                report = cli("--pixel-diff", "--diagnostics", *flags, inputs=[a, b])
                self.assertIsNone(report["pixel_diff"]["cells"][0]["jpeg_control_count"])

    @diagnostics
    def test_one_gaussian_window(self):
        a = Image.new("RGB", (11, 11))
        b = a.copy()
        b.putpixel((5, 5), (255, 0, 0))
        weight = sum(math.exp(-i * i / (2 * 1.5 ** 2)) for i in range(-5, 6)) ** -2
        mean = weight * 0.299
        variance = weight * (1 - weight) * 0.299 ** 2
        expected = 0.01 ** 2 / (mean ** 2 + 0.01 ** 2) * 0.03 ** 2 / (variance + 0.03 ** 2)
        self.assertAlmostEqual(compare.cell_metrics(a, b)["ssim"], expected, places=12)
        self.assertEqual(compare.cell_metrics(a, a)["ssim"], 1)


if __name__ == "__main__":
    unittest.main()
