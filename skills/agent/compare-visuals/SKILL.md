---
name: compare-visuals
description: Use to compare references, screenshots, artwork, game scenes, or timestamped frames for visual regressions, fidelity or motion timing. A single image without a comparison target supports critique only.
---

# Compare Visuals

Deliver an evidence-backed map of **what changed and where**, keeping unresolved differences in a separate list.

1. **Pin inputs.** Retain originals, name each role, read pixel dimensions when available, and record relevant conditions (framing, capture time, orientation, scale, backdrop, encoding, color profile). Define target differences and in-scope regions/states.
2. **Choose coordinate basis.** Use raw coordinates for layout, framing, and crop checks. To compare intrinsic subject shape across changed cameras/sizes, register a separate copy via shared landmarks while keeping the raw view, and log the transform and excluded area. Apply pixel metrics only to genuinely aligned, comparable captures (equal dimensions alone do not guarantee comparability).
3. **Scan then localize.** Inspect full images at equal display scale, sweeping regions and matching visible elements in both directions to catch additions and omissions. Pick targeted methods from [references/methods.md](references/methods.md) and [methods without pixel subtraction](references/methods.md#methods-without-pixel-subtraction).
4. **Report and verify.** For each finding state image/region, coordinates or landmark, observed change, measurable magnitude, and evidence. Separate confirmed change, suspected cause, expected change, and insufficient evidence. For repairs, rerun all pinned cases and retain reference, before, after, and derived views.

Use a visual pass for broad questions. For acceptance, list the required states, tolerances and critical features before grading. Report pass, fail or insufficient evidence per case. Keep design fidelity and preview-to-runtime parity separate. For scenes with changing cameras or lighting, match poses and freeze effects or compare landmarks. For motion, compare timing and appearance independently on timestamped frames. A still cannot verify timing.

For layered UI, isolate one layer at a time when the source allows it. Check residual copies, spill and inactive layers in each affected state and viewport. With flattened captures alone, mark identical stacked copies as unverified.

Check each thin-line join independently at 1:1 and enlarged. Trace continuity and measure width across the join. A visible gap, step or doubled stroke fails even when the region passes its pixel threshold.

For animated UI, [compare timing and appearance separately](references/methods.md#comparing-motion). When a design SVG becomes a bitmap, [check the replacement artwork](references/methods.md#comparing-replacement-artwork) at its in-game size.

## Offline CLI contact sheet & same-matte pixel cancellation

With Python and Pillow, run the following from this skill's directory using actual input paths and a separate output directory. With previews alone, use [landmarks and visual inspection](references/methods.md#methods-without-pixel-subtraction) and limit conclusions to visible differences. If neither images nor measurements are available, identify the missing evidence.

```text
python scripts/compare.py A B OUTPUT
python scripts/compare.py board-html.png board-native.jpg OUTPUT --pixel-diff --cells cells.json --profile-x 115
python scripts/compare.py A B OUTPUT --crop-a X,Y,W,H --crop-b X,Y,W,H --pixel-diff --gain 3
```

- To isolate shadows and glows, render both views over an identical midtone matte at the same native resolution. Mark any resampled pair as diagnostic only. Do not accept a downscaled capture as 1:1 evidence.
- `--pixel-diff` emits:
    - `compare.png` shows both images and their amplified RGB difference on a shared gray matte. `comparison.json` includes per-cell color and alpha counts.
    - `proof-board.png` shows a signed difference centered on gray and an AA-filtered CIELAB $\Delta E$ map. Use `--profile-x` or `--profile-y` to measure weighted luma along an edge.
- For mismatched 3D backdrops, use frozen-frame effect toggles or [non-subtractive methods](references/methods.md#methods-without-pixel-subtraction). Keep resized or registered copies separate from 1:1 acceptance evidence.
- Use color-profile-normalized originals for color judgments and cross-check highlighted regions against both originals.

Use unique labels and distinct, in-bounds integer boxes for `--cells`. Add `--diagnostics` with NumPy and scikit-image for per-cell ΔE00 and luma SSIM (minimum 11×11). For matched original PNG/JPEG pairs, compare `jpeg_control_count` to the raw count to isolate possible compression artifacts. Gate on `over32_count` and area before rounding. Inspect thin edges and glyphs separately even when the surrounding control passes.

For transparent assets, also check `changed_alpha_pixels` globally and in each cell. It counts absolute alpha differences at or above `--threshold` (default 4, use 1 for exact alpha). A matching gray composite can hide opacity changes. Check affected edges on light and dark backdrops before acceptance.
