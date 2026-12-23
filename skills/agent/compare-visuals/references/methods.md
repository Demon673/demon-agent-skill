# Image Comparison Methods

Pick the method that isolates the target signal while holding unrelated variables constant.

## Question-to-method guide

- **Added, removed, or misplaced parts**: inspect side-by-side at fit and 1:1; run a grid sweep with bidirectional part matching to catch low-pixel omissions.
- **Placement, size, crop, or spacing shift**: use same-origin overlay, blink/wipe, or two-color edge overlay and measure boxes/gaps; raw coordinates measure layout shift, registered copies measure post-alignment subject geometry.
- **Outline or silhouette change across backdrops**: compare equal-scale edge/mask overlays (landmark-registered when needed) and verify against originals since shadows and textures emit edges.
- **Exact change on aligned captures**: run per-channel diff (`--pixel-diff`) with stated threshold, gain, changed-tile ranking, and a lossy noise baseline; scores triage changes rather than prove perceptual equivalence.
- **Color, opacity, gradient, or lighting shift**: match color space/lighting, sample flat patches or line profiles, and composite cutouts on dark and light backdrops for alpha edges; report coordinates, units, and RGB/alpha deltas separately from lighting/compression.
- **Text or fine texture change.** Compare [optical vertical alignment](#optical-vertical-alignment), wrapping and edge softness in matched 1:1 crops.
- **Motion differences**. [Compare playback timing and appearance](#comparing-motion) using separate frame pairs.

## Methods without pixel subtraction

- **Independent inventories**: list parts/text per region in each image separately before bidirectional matching (works across framing/backdrop shifts; occluded parts stay unknown).
- **Landmark ratios**: measure spans relative to a shared on-plane subject span across scales; keep raw coordinates when absolute size matters.
- **Silhouette & negative space**: compare inter-part gaps and margins even when outer boxes match.
- **Thumbnail, grayscale & 1:1**: inspect weight/hierarchy at thumbnail scale, contrast vs hue in grayscale, and fine details at 1:1 on originals.
- **Row/column occupancy**: count foreground pixels per row/column independently to spot uneven gaps, baseline drift, or missing repeated items.
- **Repeat / third reference**: separate lighting/motion variance from regressions and verify intent against source artwork.

## Capture branches

- **UI / screenshot regression**: pin device, orientation, dimensions, safe-area origin, active input, language, data, scroll position, and animation phase; keep logical UI coordinates distinct from screenshot pixels and include expected hidden states. Use matched capture dimensions, scale and matte for direct pixel comparisons.
- **Rendering effect / visual edit**: hold renderer, geometry, state, and backdrop fixed while toggling one effect; record on/off/amplified diff with threshold, gain, and encoding; limit pixel-diff claims to matched-backdrop pairs.
- **Different scene / camera**: keep raw views, align landmarks only for intrinsic shape, and report crops, masks, unmatched areas, and lighting/occlusion caveats.

## Design and runtime style comparison

1. **Verify the reference first.** Render the signed page in its original state, locale, viewport and animation phase. Wait for fonts and layout. For visual checks, reproduce the reference data in the production view when possible. Flag unmatched content and verify real gameplay outcomes separately. Save the intact page and check it against the approved capture. Read computed styles including inherited variables, pseudo-elements and shadow order. For the matte board, isolate the actual DOM subtree and the compiled production widget. Preserve ancestor styles, clipping and scale. Verify that moving the widget changed only its origin and surroundings. If column one looks wrong, fix the capture before tuning native paint.
2. **Separate paint from typography.** Keep the full 1:1 pair. When judging styles, also hide text and its effects on both sides without reflow. Preserve icons, chip backgrounds and measured text space. Check descendant bounds before and after. Use CSS visibility or transparent text fill for mixed content. Freeze the laid-out widget before hiding labels. Keep glyph gradients and shadows in a separate check when they matter.
3. **Isolate the disputed layer.** If the mismatch remains, show just the fill, rim, stripe, glow, icon or shadow in the same slot on both sides. Keep its clip and opacity ancestors. If hiding siblings changes blending, toggle only the effect on each complete widget. Compare both contributions and the composite. A match in isolation with a mismatch in context points to paint order, clipping or group opacity.
4. **Measure where the effect lives.** Reuse fixed `--cells` boxes across reference, before and after. Include a tight feature box alongside the full widget with bleed. For a thin gradient, sample the actual rows across stops and midpoints. For shadows, sample perpendicular to a clean edge through the full falloff. Crop first for a local profile. `--profile-x` fixes x and scans vertically, `--profile-y` fixes y and scans horizontally. Coordinates are post-crop. The CLI averages the entire scan, even outside cells.
5. **Test the cause and recompose.** Change one suspected property, predict which pixels should move and recapture. If the residual persists, check the reference, geometry, blend order and encoding before changing another value. Recheck the complete production widget at rest and in the affected motion/device states. Report the local change and remaining visible differences. A low board average cannot clear a missing icon, visible seam or wrong gradient.

**Rounded edges.** Group visible edges by how they are drawn, including nested panels, rows, fills and control states. Check each treatment at 1:1, then enlarge both turns with nearest-neighbor sampling. Keep separate cells for each end and the straight run. Trace both contours of a border or inset, the outer clip of a masked fill, and the intentional clearance of a detached mark. Check the smallest size and a moving frame for layers that can separate. A visible cut, gap, overshoot or doubled rim fails even when the pixel score passes.

For example, these two cells measure a card and a 2px line separately. Replace the coordinates with measured bounds.

```json
[
	{ "label": "Card with bleed", "box": [583, 390, 570, 126] },
	{ "label": "Top line", "box": [607, 414, 522, 2] }
]
```

Cell errors use the mean absolute RGB channel difference per pixel on a 0–255 scale before gain. `over32_pct` counts the percentage above 32 within that box. A whole gradient can be visibly off while this percentage stays zero. Check the mean, p95 and RGB samples too. If using a custom foreground mask, freeze the union of visible pixels across reference, before and after. State the mask threshold and denominator. Keep soft tails in the profile. Do not select a tolerance from the observed result.

**Thin features in JPEG.** Compare a JPEG copy of the reference with the original using the capture's quantization and chroma subsampling when known. If needed, inspect a nearest-neighbor enlargement of the original runtime texture **before** JPEG encoding and sample block interiors. Keep this diagnostic separate from the untouched 1:1 pair. Enlarging a saved JPEG cannot recover lost color.

## Optical vertical alignment

1. Compare the same row and text at 1:1 on desktop and a small screen. Use the row’s top edge as the origin. Isolate visible letter, digit and icon strokes from transparent padding, shadows and glow without changing layout.
2. For centered rows, compare the midpoint of each element’s top and bottom ink edges. For baseline alignment, use matching flat-bottomed glyphs and exclude descenders from the baseline estimate. Record the signed vertical gap between large and small text, and between icon and text centers, in both reference and native captures.
3. Preserve the reference gaps at each size. Check font metrics, line height and icon padding before adjusting the affected element. Avoid a single fixed offset across sizes. Restore effects and recheck the full row.

## Comparing motion

Replay the actual reference interaction and production view from the same trigger. A static preview can suppress effects. Label frames with actual elapsed times. Sample around the disputed peak or handoff and repeat that interval if a capture missed it.

- **Timing.** Compare unshifted frames at equal elapsed times. Track position, opacity or displayed value through the transition. A sweep can have the right width and still be late. Report its peak position separately from its width.
- **Appearance.** Pair frames at the same visible phase, such as a sweep crossing a divider or a second pulse peaking. Keep both timestamps and disclose any time shift. Use [layer comparison](#design-and-runtime-style-comparison) on aligned frames. For a sweep, subtract the settled background along a clean strip and measure peak brightness, width at a stated threshold and falloff at the edges. This pair alone cannot establish playback speed.
- **Continuity.** Track adjacent bounds through queue changes to catch jumps, overlaps and clipping between correct endpoints. Check the final value and callback count after interruption or reduced motion. Watch for late callbacks that restart the effect.

## Comparing replacement artwork

Distinguish a raster export of the same SVG from an approved redraw or generated bitmap. Check project permissions for exact reuse and permission to create new art.

1. Compare isolated artwork at its intended display size, including the smallest supported variant. For icon atlases, pair each design glyph with its bound runtime crop at 1:1 on the same matte. Check stroke weight, visible bounds, transparent padding and optical center. Then compare the same states in the full widget. Report both results separately. If only the widget differs, inspect pixel alignment, scaling, tint, opacity, clipping and glow.
2. Allow minor rasterization differences. For an approved replacement, small variations in texture, highlights or contour detail are also acceptable when the subject, direction, defining silhouette, proportions, visual weight, palette and readability remain consistent. A missing identifying feature, reversed arrow or icon that becomes indistinct on a phone needs correction.
3. Keep the full diff and label the artwork separately. Record the specific variation accepted and why. If needed, hide the art on both sides without changing layout to test the surrounding UI. The allowance covers only the artwork itself. Keep placement, state cues, borders, shadows and motion under their original checks.

## Reading the cancellation image

Treat bright patterns in column three as hypotheses. Verify against both originals and the isolated layer.

| Pattern                                   | Check                                                              | Repair to test                                                                                                                  |
| ----------------------------------------- | ------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------- |
| Tinted matte or flat fill                 | Sample empty space, then the interior and ancestor opacity         | Match the matte first, then the surface token, tint and alpha                                                                   |
| Missing halo or abrupt cutoff             | Inspect the full effect bounds and every clipping ancestor         | Allow bleed around the card and keep the shadow inside the fading group                                                         |
| Doubled rim or missing top highlight      | Compare top and bottom rows, inset order and corner shape          | Use an inner stroke and a corner-following inset shadow where authored. Keep opaque stripes above the rim if the reference does |
| Seam beside an accent bar                 | Check x origin, width and the bar's own resolved corner radii      | Flush the bar to the edge. Preserve independent rounding when its narrow box produces a different radius from the card          |
| Gradient stops match but the ramp differs | Sample RGB and alpha between stops, then isolate overlapping glows | Correct the layer order or gradient bounds first. Add intermediate stops only for confirmed interpolation drift                 |
| Bright icon silhouette                    | Check asset, tint, transparent padding and visible stroke weight   | Center and size the visible glyph within its existing slot                                                                      |
| Ghosted text or outlined digits           | Compare baseline, ink bounds, offset shadow and stroke separately  | Check font fallback and the shadow's offset and opacity before resizing text                                                    |
| Wrong edge profile                        | Compare onset, offset, peak, cutoff and falloff                    | Match hard or soft edges to the computed reference. Verify native blur by measurement                                           |
