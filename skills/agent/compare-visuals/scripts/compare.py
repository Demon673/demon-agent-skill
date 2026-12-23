"""Offline UI visual comparison: aligned crops, 128 gray-midpoint subtraction, CIELAB Delta-E (AA-filtered), and 1D edge profiles."""

import argparse
import json
import math
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageOps, JpegImagePlugin

LUMA = (0.299, 0.587, 0.114)


def luma(rgb):
    return LUMA[0] * rgb[0] + LUMA[1] * rgb[1] + LUMA[2] * rgb[2]


def load(path):
    with Image.open(path) as source:
        if getattr(source, "n_frames", 1) != 1:
            raise ValueError(f"{path.name}: extract matched frames before comparison")
        profile = source.info.get("icc_profile")
        meta = {
            "file": path.name,
            "encoding": source.format,
            "raw_size": list(source.size),
            "exif_orientation": source.getexif().get(274, 1),
        }
        image = ImageOps.exif_transpose(source).convert("RGBA")
        jpeg = None
        if source.format == "JPEG" and source.mode == "RGB" and source.info.get("adobe_transform") != 0:
            jpeg = source.quantization, JpegImagePlugin.get_sampling(source), source.layer
    meta.update(display_size=list(image.size), embedded_profile=bool(profile))
    return image, profile, meta, jpeg


def jpeg_control(reference, jpeg):
    """Encode once before any cell crop to preserve the original JPEG block grid."""
    tables, sampling, layers = jpeg
    if not tables or sampling not in (0, 1, 2):
        return None
    try:
        with BytesIO() as data:
            reference.save(data, "JPEG", qtables=tables, subsampling=sampling)
            with Image.open(data) as control:
                # Pillow can remap tables or clamp their values.
                if control.quantization != tables or control.layer != layers:
                    return None
                return control.convert("RGB")
    except (OSError, ValueError, OverflowError):
        return None


def flatten(image, bg="#808080"):
    return Image.alpha_composite(Image.new("RGBA", image.size, bg), image).convert("RGB")


def parse_box(value):
    parts = [int(part.strip()) for part in value.split(",")]
    if len(parts) != 4 or parts[2] <= 0 or parts[3] <= 0:
        raise argparse.ArgumentTypeError("crop must be x,y,w,h with positive width and height")
    x, y, w, h = parts
    return (x, y, x + w, y + h)


def crop_image(image, box):
    if box is None:
        return image, None
    x0, y0, x1, y1 = box
    clamped = (max(0, x0), max(0, y0), min(image.width, x1), min(image.height, y1))
    if clamped[2] <= clamped[0] or clamped[3] <= clamped[1]:
        raise ValueError(f"crop {box} falls outside {image.size}")
    return image.crop(clamped), list(clamped)


def read_cells(path, size):
    def unique_keys(pairs):
        obj = dict(pairs)
        if len(obj) != len(pairs):
            raise ValueError("duplicate JSON key")
        return obj

    cells = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_keys)
    if not isinstance(cells, list) or not cells:
        raise ValueError("expected a non-empty list of cells")
    labels, boxes = set(), set()
    for i, cell in enumerate(cells):
        if not isinstance(cell, dict) or cell.keys() != {"label", "box"}:
            raise ValueError(f"cell {i}: expected exactly label and box")
        label, box = cell["label"], cell["box"]
        if not isinstance(label, str) or not label.strip() or not label.isprintable():
            raise ValueError(f"cell {i}: expected a non-empty printable label")
        if label.strip() in labels:
            raise ValueError(f"cell {i}: duplicate label {label!r}")
        labels.add(label.strip())
        if not isinstance(box, list) or len(box) != 4 or any(type(n) is not int for n in box):
            raise ValueError(f"cell {label!r}: expected integer box [x,y,w,h]")
        x, y, w, h = box
        if x < 0 or y < 0 or w <= 0 or h <= 0 or x + w > size[0] or y + h > size[1]:
            raise ValueError(f"cell {label!r}: empty or out-of-bounds box {box} for {size}")
        if tuple(box) in boxes:
            raise ValueError(f"cell {label!r}: duplicate box {box}")
        boxes.add(tuple(box))
    return cells


def cell_metrics(a, b, *, diagnostics=True):
    """Measure equal, non-empty RGB crops without filtering antialiased pixels."""
    if a.mode != "RGB" or b.mode != "RGB" or a.size != b.size or min(a.size) < 1:
        raise ValueError("expected non-empty RGB crops of equal size")
    delta = ImageChops.difference(a, b)
    pixels = delta.get_flattened_data() if hasattr(delta, "get_flattened_data") else delta.getdata()
    errs = sorted(sum(pixel) / 3.0 for pixel in pixels)
    count = sum(e > 32 for e in errs)
    metrics = {
        "mean": round(sum(errs) / len(errs), 2),
        "p95": round(errs[int(0.95 * len(errs))], 1),
        "max": round(errs[-1], 1),
        "over32_pct": round(100.0 * count / len(errs), 2),
        "over32_count": count,
    }
    if not diagnostics:
        return metrics

    import numpy as np
    from skimage.color import deltaE_ciede2000, rgb2lab
    from skimage.metrics import structural_similarity

    left, right = np.asarray(a), np.asarray(b)
    ssim = None
    if min(a.size) >= 11:
        ssim = float(structural_similarity(
            left @ LUMA, right @ LUMA, data_range=255, win_size=11,
            gaussian_weights=True, sigma=1.5, use_sample_covariance=False,
        ))
    de00 = deltaE_ciede2000(rgb2lab(left), rgb2lab(right))
    metrics.update(ssim=ssim, de00_mean=float(de00.mean()), de00_p95=float(np.percentile(de00, 95)))
    return metrics


def rgb_to_lab(r, g, b):
    """Convert sRGB 0..255 to CIELAB (D65)."""
    def lin(c):
        c /= 255.0
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    rl, gl, bl = lin(r), lin(g), lin(b)
    x = (rl * 0.4124564 + gl * 0.3575761 + bl * 0.1804375) / 0.95047
    y = rl * 0.2126729 + gl * 0.7151522 + bl * 0.0721750
    z = (rl * 0.0193339 + gl * 0.1191920 + bl * 0.8503274) / 1.08883

    def f(t):
        return t ** (1.0 / 3.0) if t > 0.008856 else (7.787 * t) + (16.0 / 116.0)

    fx, fy, fz = f(x), f(y), f(z)
    return (116.0 * fy - 16.0, 500.0 * (fx - fy), 200.0 * (fy - fz))


def is_antialiased(px, x, y, w, h):
    """Detect single-pixel anti-aliasing transition in 3x3 neighborhood (Pixelmatch-style heuristic)."""
    if x <= 0 or y <= 0 or x >= w - 1 or y >= h - 1:
        return False
    c = px[x, y]
    lc = luma(c)
    zeroes = 0
    min_d = 0.0
    max_d = 0.0
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dx == 0 and dy == 0:
                continue
            n = px[x + dx, y + dy]
            d = luma(n) - lc
            if abs(d) < 1.5:
                zeroes += 1
                if zeroes > 2:
                    return False
            if d < min_d:
                min_d = d
            if d > max_d:
                max_d = d
    return min_d < -12.0 and max_d > 12.0


def sample_profile(im_a, im_b, axis, coord):
    """Sample a 1px cross-section and compute mean channel MAE."""
    pa, pb = im_a.load(), im_b.load()
    w, h = im_a.size
    length = h if axis == "x" else w
    ref_luma, dev_luma, abs_err = [], [], []
    for i in range(length):
        ca = pa[coord, i] if axis == "x" else pa[i, coord]
        cb = pb[coord, i] if axis == "x" else pb[i, coord]
        la = round(luma(ca), 2)
        lb = round(luma(cb), 2)
        ref_luma.append(la)
        dev_luma.append(lb)
        abs_err.append((abs(ca[0] - cb[0]) + abs(ca[1] - cb[1]) + abs(ca[2] - cb[2])) / 3.0)
    return {
        "axis": axis,
        "coord": coord,
        "length": length,
        "mean_channel_mae": round(sum(abs_err) / max(1, len(abs_err)), 3),
        "max_channel_mae": round(max(abs_err) if abs_err else 0.0, 3),
        "a_luma": ref_luma,
        "b_luma": dev_luma,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("a", type=Path, help="reference image A (e.g. HTML design)")
    parser.add_argument("b", type=Path, help="target image B (e.g. runtime capture)")
    parser.add_argument("output", type=Path, help="evidence output directory")
    parser.add_argument("--crop-a", type=parse_box, help="optional x,y,w,h crop for image A")
    parser.add_argument("--crop-b", type=parse_box, help="optional x,y,w,h crop for image B")
    parser.add_argument(
        "--align-to-a",
        action="store_true",
        help="register a separate copy of B (after crop) to A's size when comparing across viewports",
    )
    parser.add_argument("--pixel-diff", action="store_true", help="emit midpoint-gray, CIELAB Delta-E, and 2x2 proof board")
    parser.add_argument("--threshold", default=4, type=int, choices=range(1, 256), metavar="1-255")
    parser.add_argument("--de-threshold", default=4.0, type=float, help="CIELAB Delta-E perceptual threshold (default 4.0)")
    parser.add_argument("--gain", default=3, type=int, choices=range(1, 33), metavar="1-32", help="diff amplification factor (default: 3)")
    parser.add_argument("--zoom", default=1, type=int, choices=range(1, 5), help="nearest-neighbor zoom factor for proof-board.png")
    parser.add_argument("--cells", type=Path, help="optional JSON list of {label, box:[x,y,w,h]} cells for a multi-widget 3-column compare.png")
    parser.add_argument("--diagnostics", action="store_true", help="add per-cell luminance SSIM, CIEDE2000 and JPEG control for aligned original PNG/JPEG pairs (requires --pixel-diff, numpy and scikit-image)")
    parser.add_argument("--profile-x", type=int, help="sample vertical 1px luminance/RGB profile at x (post-crop)")
    parser.add_argument("--profile-y", type=int, help="sample horizontal 1px luminance/RGB profile at y (post-crop)")
    args = parser.parse_args()
    if (args.cells is not None or args.diagnostics) and not args.pixel_diff:
        parser.error("--cells and --diagnostics require --pixel-diff")
    if not math.isfinite(args.de_threshold) or args.de_threshold < 0:
        parser.error("--de-threshold must be finite and nonnegative")
    if not args.pixel_diff and (args.profile_x is not None or args.profile_y is not None):
        parser.error("profiles require --pixel-diff")
    # Never replace either source with a derived view.
    outputs = {"side-by-side.png", "comparison.json", "difference.png", "cancel-rgb.png",
               "compare.png", "midpoint-diff.png", "delta-e.png", "proof-board.png"}
    for source in (args.a, args.b, args.cells):
        if source and any((args.output / name).resolve() == source.resolve() for name in outputs):
            parser.error("output would overwrite an input")

    a, profile_a, meta_a, _ = load(args.a)
    b, profile_b, meta_b, jpeg = load(args.b)
    a_work, crop_a = crop_image(a, args.crop_a)
    b_work, crop_b = crop_image(b, args.crop_b)
    for axis, value, extent in zip("xy", (args.profile_x, args.profile_y), a_work.size):
        if value is not None and not 0 <= value < extent:
            parser.error(f"--profile-{axis} outside comparison area")
    b_aligned = b_work
    transform = None
    if args.align_to_a and b_work.size != a_work.size:
        b_aligned = b_work.resize(a_work.size, Image.Resampling.LANCZOS)
        transform = {"from": list(b_work.size), "to": list(a_work.size), "resampling": "LANCZOS"}
    if args.pixel_diff and (a_work.size != b_aligned.size or profile_a != profile_b):
        parser.error("pixel diff needs equal display sizes (or --align-to-a) and matching color profiles")

    try:
        specs = read_cells(args.cells, a_work.size) if args.cells is not None else None
    except (OSError, ValueError) as exc:
        parser.error(f"--cells: {exc}")

    flat_a, flat_b_raw, flat_b = flatten(a_work), flatten(b_work), flatten(b_aligned)
    args.output.mkdir(parents=True, exist_ok=True)
    sheet = Image.new("RGB", (flat_a.width + flat_b_raw.width + 8, max(flat_a.height, flat_b_raw.height) + 24), "#242831")
    labels = ImageDraw.Draw(sheet)
    for x, image, label in [(0, flat_a, "A"), (flat_a.width + 8, flat_b_raw, "B")]:
        labels.text((x + 3, 5), f"{label} {image.width}x{image.height}", fill="white")
        sheet.paste(image, (x, 24))
    sheet.save(args.output / "side-by-side.png")
    report = {"a": meta_a, "b": meta_b, "crop_a": crop_a, "crop_b": crop_b, "align_transform": transform}

    if args.pixel_diff:
        w, h = flat_a.size
        pa, pb = flat_a.load(), flat_b.load()
        r_diff, g_diff, b_diff = ImageChops.difference(flat_a, flat_b).split()
        rgb_max = ImageChops.lighter(r_diff, ImageChops.lighter(g_diff, b_diff))
        alpha_diff = ImageChops.difference(a_work.getchannel("A"), b_aligned.getchannel("A"))
        delta = ImageChops.lighter(rgb_max, alpha_diff)
        threshold, gain, de_thr = args.threshold, args.gain, args.de_threshold
        alpha_count = sum(alpha_diff.histogram()[threshold:])
        mask = delta.point(lambda n: 255 if n >= threshold else 0)
        amplified = delta.point(lambda n: min(255, (n - threshold + 1) * gain) if n >= threshold else 0)
        ImageOps.colorize(amplified, "#10151f", "#ff7748").save(args.output / "difference.png")

        # 0. pure-black RGB cancellation: |A - B| * gain per channel + 3-column compare.png (A | B | |A-B|*gain)
        cancel_rgb = ImageChops.difference(flat_a, flat_b).point(lambda n: min(255, n * gain))
        cancel_rgb.save(args.output / "cancel-rgb.png")

        control = None
        if (args.diagnostics and jpeg and meta_a["encoding"] == "PNG"
                and meta_a["exif_orientation"] == meta_b["exif_orientation"] == 1
                and crop_a is None and crop_b is None and transform is None):
            control = jpeg_control(flat_a, jpeg)

        def build_strip(label, ca, cb, cd, box=None):
            sw, sh = ca.size
            try:
                metrics = cell_metrics(ca, cb, diagnostics=args.diagnostics)
            except ImportError as exc:
                parser.error(f"--diagnostics needs numpy and scikit-image: {exc}")
            metrics["changed_alpha_pixels"] = sum(alpha_diff.crop(box).histogram()[threshold:]) if box else alpha_count
            if args.diagnostics:
                metrics["jpeg_control_count"] = None
                if control is not None:
                    sample = control.crop(box) if box else control
                    metrics["jpeg_control_count"] = cell_metrics(sample, cb, diagnostics=False)["over32_count"]
            over32 = 100.0 * metrics["over32_count"] / (sw * sh)
            strip = Image.new("RGB", (sw * 3 + 4, sh + 22), "#1b1d24")
            ImageDraw.Draw(strip).text(
                (4, 4),
                f"{label}  |  A  |  B  |  |A-B|x{gain}  (mean={metrics['mean']:.2f}/255, "
                f"p95={metrics['p95']:.0f}, max={metrics['max']:.0f}, >32={over32:.1f}%, alpha={metrics['changed_alpha_pixels']}px)",
                fill="#ffd23f",
            )
            strip.paste(ca, (0, 22))
            strip.paste(cb, (sw + 2, 22))
            strip.paste(cd, (sw * 2 + 4, 22))
            return strip, {"label": label, "box": [0, 0, sw, sh], **metrics}

        cell_reports = []
        if specs is not None:
            strips = []
            for spec in specs:
                cx, cy, cw, ch = spec["box"]
                box = (cx, cy, cx + cw, cy + ch)
                st, rep = build_strip(spec["label"], flat_a.crop(box), flat_b.crop(box), cancel_rgb.crop(box), box)
                rep["box"] = [cx, cy, cw, ch]
                strips.append(st)
                cell_reports.append(rep)
            pad_c = 8
            cboard = Image.new("RGB", (max(s.width for s in strips) + pad_c * 2, sum(s.height + pad_c for s in strips) + pad_c), "#11131a")
            yy_c = pad_c
            for st in strips:
                cboard.paste(st, (pad_c, yy_c))
                yy_c += st.height + pad_c
            cboard.save(args.output / "compare.png")
        else:
            st, rep = build_strip(f"Widget ({w}x{h})", flat_a, flat_b, cancel_rgb)
            cell_reports.append(rep)
            st.save(args.output / "compare.png")

        # 1. Gray-midpoint signed subtraction: 128 + gain*(B - A) per RGB channel (calm gray = 0 diff; white = B brighter/missing dark shadow; black = B darker/missing bright glow)
        midpoint = Image.new("RGB", (w, h), (128, 128, 128))
        pm = midpoint.load()
        # 2. Perceptual CIELAB Delta-E map with anti-aliasing filter
        de_img = Image.new("RGB", (w, h), (16, 20, 28))
        pde = de_img.load()
        lab_cache = {}
        de_values = []
        channel_err_sum = 0.0
        perceptual_changed = 0
        aa_ignored = 0

        for y in range(h):
            for x in range(w):
                ca, cb = pa[x, y], pb[x, y]
                pm[x, y] = (
                    max(0, min(255, 128 + (cb[0] - ca[0]) * gain)),
                    max(0, min(255, 128 + (cb[1] - ca[1]) * gain)),
                    max(0, min(255, 128 + (cb[2] - ca[2]) * gain)),
                )
                channel_err_sum += (abs(ca[0] - cb[0]) + abs(ca[1] - cb[1]) + abs(ca[2] - cb[2])) / 3.0
                if ca == cb:
                    de_values.append(0.0)
                    continue
                la = lab_cache.get(ca)
                if la is None:
                    la = rgb_to_lab(*ca)
                    lab_cache[ca] = la
                lb = lab_cache.get(cb)
                if lb is None:
                    lb = rgb_to_lab(*cb)
                    lab_cache[cb] = lb
                de = math.sqrt((la[0] - lb[0]) ** 2 + (la[1] - lb[1]) ** 2 + (la[2] - lb[2]) ** 2)
                de_values.append(de)
                if de >= de_thr:
                    if is_antialiased(pa, x, y, w, h) or is_antialiased(pb, x, y, w, h):
                        aa_ignored += 1
                        pde[x, y] = (54, 62, 78)  # muted slate = ignored AA edge
                    else:
                        perceptual_changed += 1
                        t = min(1.0, (de - de_thr) / 28.0)
                        pde[x, y] = (int(220 + 35 * t), int(145 * (1.0 - t) + 45 * t), int(35 * (1.0 - t) + 28 * t))

        midpoint.save(args.output / "midpoint-diff.png")
        de_img.save(args.output / "delta-e.png")

        total = max(1, w * h)
        mean_mae = channel_err_sum / total
        mean_de = sum(de_values) / total
        p95_de = sorted(de_values)[min(len(de_values) - 1, int(0.95 * len(de_values)))]
        pct_match = 100.0 * (total - perceptual_changed) / total

        # 2x2 Proof Board (A | B / Gray Midpoint Diff | AA-filtered CIELAB Delta-E)
        z = args.zoom
        zw, zh = w * z, h * z
        pad = 14
        board = Image.new("RGB", (zw * 2 + pad * 3, zh * 2 + pad * 3 + 48), "#151821")
        draw = ImageDraw.Draw(board)
        header = (
            f"ALIGNED DIFF ({w}x{h}, zoom {z}x)  |  Alpha changed: {alpha_count}px  |  RGB on gray MAE: {mean_mae:.2f}/255  |  "
            f"Mean dE: {mean_de:.2f} (p95={p95_de:.1f})  |  Perceptual Match(dE<{de_thr:g}, AA-filtered): {pct_match:.1f}%"
        )
        draw.text((pad, 8), header, fill="#ffd23f")
        panels = [
            (pad, 34, flat_a, f"A: Reference ({a_work.width}x{a_work.height})"),
            (pad * 2 + zw, 34, flat_b, f"B: Target ({b_work.width}x{b_work.height})"),
            (pad, 48 + zh + pad, midpoint, f"C: 128 Gray-Midpoint Signed Diff (x{gain}, gray=0, white=B+, black=B-)"),
            (pad * 2 + zw, 48 + zh + pad, de_img, f"D: CIELAB dE >= {de_thr:g} (amber/red=real diff, slate=AA ignored)"),
        ]
        for px, py, img, title in panels:
            draw.text((px, py - 15), title, fill="#e8eaf0")
            board.paste(img.resize((zw, zh), Image.Resampling.NEAREST) if z > 1 else img, (px, py))
        board.save(args.output / "proof-board.png")

        tiles = []
        for row in range(8):
            for col in range(8):
                box = (col * w // 8, row * h // 8, (col + 1) * w // 8, (row + 1) * h // 8)
                changed = mask.crop(box).histogram()[255]
                if changed:
                    tiles.append({"box": list(box), "pixels": changed})
        report["pixel_diff"] = {
            "threshold": threshold,
            "de_threshold": de_thr,
            "gain": gain,
            "mean_channel_mae": round(mean_mae, 3),
            "mean_delta_e": round(mean_de, 3),
            "p95_delta_e": round(p95_de, 3),
            "perceptual_match_pct": round(pct_match, 2),
            "perceptual_changed_pixels": perceptual_changed,
            "aa_ignored_pixels": aa_ignored,
            "changed_pixels": mask.histogram()[255],
            "changed_alpha_pixels": alpha_count,
            "bounds": list(mask.getbbox()) if mask.getbbox() else None,
            "cells": cell_reports,
            "tiles": sorted(tiles, key=lambda tile: -tile["pixels"]),
        }
        profiles = {}
        if args.profile_x is not None and 0 <= args.profile_x < w:
            profiles["x"] = sample_profile(flat_a, flat_b, "x", args.profile_x)
        if args.profile_y is not None and 0 <= args.profile_y < h:
            profiles["y"] = sample_profile(flat_a, flat_b, "y", args.profile_y)
        if profiles:
            report["profiles"] = profiles

    (args.output / "comparison.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
