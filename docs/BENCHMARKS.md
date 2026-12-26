# Benchmarks

Speed and picture of the three versions of Filigree next to AMD's FSR 4.1.2, cyboman's builds and NoExcuse-SR. Filigree is built on cyboman's beta 4 here; [0.1.0 was built on beta 3](#from-beta-3-to-beta-4).

Every number here, in the README and in the charts is in [`data/benchmarks.json`](data/benchmarks.json); `scripts/charts.py` draws the charts from it. [`data/scenes.tsv`](data/scenes.tsv) has every metric of every synthetic scene. How each number is measured:
[test method](research/test-method.md).

**On this page:** [summary](#summary) · [setup](#setup) · [speed and picture](#speed-and-picture-in-amds-fsr-sample) · [closeness to native and AMD](#closeness-to-native-and-to-amds-picture) · [thin detail in motion](#thin-detail-in-motion) · [closeness to the truth](#closeness-to-the-truth-in-motion) · [what each detail rule adds](#what-each-detail-rule-adds) · [costs](#what-the-rules-cost) · [beta 3 to beta 4](#from-beta-3-to-beta-4) · [limits](#limits)

## Summary

- **Speed:** `quality` takes 2.08 ms a frame in AMD's sample at 1080p → 4K, AMD's DLL 4.21 ms. The motion rules cost 0.08 ms at 4K, the detail rules 0.08 ms more.
- **Flicker:** the motion rules take 43 % of the flicker off thin wires in a slow pan and 20 % in a fast one, against cyboman's beta 4.
- **Sharpness:** the detail rules raise fine detail from 0.609 to 0.714 of native's, and lower its error from 0.695 to 0.663.
- **AMD's picture** is still sharper (0.822), and 0.1 to 1.4 dB closer to the truth than `quality` in the 3D scenes. `quality` is ahead of it in PSNR in the sample and in pans by fractions of a pixel.
- **The weak spots:** cables that drift slowly against their background end up further from the truth with the rules than without, the picture is slightly too bright right after a sudden drop of light, and 3D scenes have more specks. See [costs](#what-the-rules-cost).

## Setup

| | |
|---|---|
| Card | Radeon RX 7800 XT (RDNA 3), Mesa 26.3.3 (RADV) |
| System | Arch Linux, linux-zen 7.3.9 and 7.3.11, Proton Wineland 11.0-20261222 |
| Date | 2026-12-26: beta 4, `fast`, `medium` and `quality`. 2026-12-23: the others. The `fast` of 0.1.0 ran on both days and took the same time (1.91 ms). The CONTROL recordings are from 2026-12-22 |
| Versions | AMD `amd_fidelityfx_upscaler_dx12.dll` 4.1.2.4555 (FidelityFX SDK 2.4.0); cyboman `beta-lossy-2026-12-26` (beta 4) and `beta-lossy-2026-12-05` (beta 3 and its `exact` DLL); NoExcuse-SR v2.2.3, built from source |
| Not used | Frame generation, OptiScaler, frame skipping (`Skip=0`) |

## Speed and picture in AMD's FSR sample

1920x1080 → 3840x2160 (Performance), camera moving, sharpening at 0.8 in every variant.

| Variant | FPS | Upscaler, ms | Harness 4K, ms | Harness 1440p, ms | PSNR, dB | tPSNR, dB | Detail | Detail error | Specks |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| AMD FSR 4.1.2, official (INT8) | 110.3 | 4.21 | 3.920 | 1.702 | 35.95 | 32.95 | 0.822 | 0.676 | 36.5 |
| cyboman `exact` | 123.2 | 3.27 | 3.118 | 1.381 | 35.96 | 32.96 | 0.822 | 0.675 | 35.5 |
| cyboman beta 4, Full model | 147.2 | 1.98 | 1.936 | 0.881 | 35.62 | 32.61 | 0.608 | 0.707 | 13.1 |
| cyboman beta 3, Full model | 147.1 | 1.97 | 1.938 | 0.879 | 35.60 | 32.60 | 0.609 | 0.709 | 13.4 |
| NoExcuse-SR `FSR4+` | 119.8 | 3.50 | 3.183 | 1.419 | 36.07 | 33.08 | 0.784 | 0.664 | 31.3 |
| NoExcuse-SR `FSR4-` | 137.0 | 2.47 | 2.217 | 1.069 | 35.17 | 32.21 | 0.570 | 0.732 | 20.5 |
| NoExcuse-SR `FSR4- Lite` | 146.1 | 2.02 | 1.782 | 0.905 | 34.95 | 32.01 | 0.529 | 0.748 | 9.1 |
| Filigree `fast` | 148.2 | 1.92 | 1.883 | 0.873 | 35.62 | 32.61 | 0.608 | 0.707 | 13.7 |
| Filigree `medium` | 146.6 | 2.00 | 1.966 | 0.904 | 35.74 | 32.73 | 0.609 | 0.695 | 13.1 |
| **Filigree `quality`** | **144.6** | **2.08** | **2.047** | **0.946** | **36.03** | **33.04** | **0.714** | **0.663** | **12.8** |

- **FPS and upscaler time** are the sample's frame rate and the GPU time of the upscaler in it: the median of three interleaved rounds.
- **Harness** is a small DirectX 12 program that feeds the DLL the same synthetic frames every time and reads GPU timestamps around `ffxDispatch`: the median of 400 frames (300 for NoExcuse-SR), and of three interleaved rounds. 4K is 1080p → 4K, 1440p is 720p → 1440p. It doesn't use
  FSR's sharpening, so the cost of `LoneDots` shows only in the sample.
- **PSNR** compares frames of a repeatable camera move with the same frames in NativeAA (no upscaling); **tPSNR** does the same with the difference between each frame and the one before, so it reacts to flicker and trails.
- **Detail** is the mean strength of fine edges relative to the reference: 1 = as sharp, less = softer. It also goes up with noise and oversharpening.
- **Detail error** is how far the finest detail is from the reference's: 0 = the same, 1 = as bad as having none.
- **Specks** are isolated pixels per million that appear for a frame and that the reference doesn't have.

How to read it:

- **`quality` and AMD's picture are about equally close to native here**, in different ways: AMD's is sharper and has more specks, `quality` is softer and cleaner.
- **`exact` and AMD's 4.1.2 give the same picture**, and so do `fast` and beta 4: the hashes of their harness frames are identical.
- **The reference favors AMD's model.** NativeAA was rendered with `exact`. NoExcuse-SR starts from other weights, so a small gap in PSNR alone doesn't prove a worse picture.
- **NoExcuse-SR's `FSR4+` and `Lite`** came out one frame late in the captures. Their frames were paired with the matching ones before scoring.
- **Beta 3 and beta 4 score the same in this scene.** The 0.02 dB between them is how far two captures of one picture can differ. What beta 4 changed [shows on thin bright lines](#from-beta-3-to-beta-4).

### Closeness to native and to AMD's picture

Frames of the same camera move, compared twice: with native 4K and with AMD's FSR 4.1.2. The difference is the RMS over all pixels in levels of 255, so 0 is the same picture. The first column is the PSNR of the table above in another unit.

| Variant | From native 4K | Detail, native = 1 | From AMD 4.1.2 | Detail, AMD = 1 |
|---|--:|--:|--:|--:|
| AMD FSR 4.1.2, official (INT8) | 4.06 | 0.822 | – | – |
| cyboman `exact` | 4.06 | 0.822 | 1.04 | 1.000 |
| cyboman beta 4, Full model | 4.22 | 0.608 | 2.28 | 0.740 |
| cyboman beta 3, Full model | 4.23 | 0.609 | 2.28 | 0.740 |
| NoExcuse-SR `FSR4+` | 4.01 | 0.784 | 1.11 | 0.953 |
| NoExcuse-SR `FSR4-` | 4.45 | 0.570 | 2.91 | 0.694 |
| NoExcuse-SR `FSR4- Lite` | 4.56 | 0.529 | 3.17 | 0.644 |
| Filigree `fast` | 4.22 | 0.608 | 2.28 | 0.740 |
| Filigree `medium` | 4.16 | 0.609 | 2.27 | 0.741 |
| **Filigree `quality`** | **4.03** | **0.714** | **2.08** | **0.868** |

- **Closer to AMD's picture doesn't mean better.** AMD's own is 4.06 from native, `quality` 4.03.
- **About 1 is as close as this can show.** `exact` gives AMD's picture bit for bit when both get the same frames, but the sample doesn't draw exactly the same frames in every run: two captures of `quality` differ by 0.72.
- The comparison with AMD uses new captures of every variant, all from 2026-12-26. Against native they repeat the published numbers to within 0.02 dB. Beta 3's column was taken with the `fast` of 0.1.0, which gives its picture bit for bit.

## Thin detail in motion

Synthetic scenes whose true picture is known: 40 frames each, the last 8 scored. *Change* is how much a detail changes from one frame to the next once its motion is taken out, in levels of 255. The true picture has none, so less is steadier. AMD's column was
measured with `exact`, and `fast` stands for beta 4 too. Sharpening is off.

**1080p → 4K (Performance)**

| Scene | AMD 4.1.2 | `fast` | `medium` | `quality` | `quality` against `fast` |
|---|--:|--:|--:|--:|--:|
| Thin wires, slow pan: change | 2.94 | 4.94 | 2.81 | 2.80 | −43 % |
| Thin wires, fast pan: change | 3.92 | 6.34 | 5.06 | 5.04 | −20 % |
| Dark wires against the sky: change | 8.84 | 13.89 | 6.52 | 6.49 | −53 % |
| Dark wires with their own motion: change | 34.56 | 32.44 | 23.03 | 22.95 | −29 % |
| Thin lines, pan by fractions of a pixel: change | 16.96 | 23.35 | 14.29 | 11.48 | −51 % |
| Cables with their own motion, by fractions of a pixel: change | 8.25 | 7.94 | 6.58 | 6.65 | −16 % |
| Fine stripes on a moving object: change | 1.23 | 5.45 | 3.96 | 3.72 | −32 % |
| Railing bars: change | 0.581 | 0.618 | 0.255 | 0.249 | −60 % |
| Background in a pan: change | 0.190 | 0.312 | 0.242 | 0.234 | −25 % |
| Foliage: change | 9.92 | 11.17 | 11.29 | 11.29 | +1 % |
| Ghost outline behind a moving object: error | 4.05 | 6.33 | 4.03 | 4.02 | −36 % |
| Areas just uncovered: PSNR, dB | 33.16 | 31.71 | 32.59 | 32.55 | +0.84 dB |
| Brightness of the wires (true: 199.6) | 189.6 | 180.4 | 182.5 | 182.3 |  |

**4K Balanced (2258x1270 → 4K)**

| Scene | AMD 4.1.2 | `fast` | `medium` | `quality` | `quality` against `fast` |
|---|--:|--:|--:|--:|--:|
| Thin wires, slow pan: change | 3.66 | 6.00 | 3.24 | 3.24 | −46 % |
| Thin wires, fast pan: change | 4.02 | 7.18 | 3.83 | 3.83 | −47 % |
| Dark wires against the sky: change | 6.66 | 9.03 | 4.68 | 4.62 | −49 % |
| Dark wires with their own motion: change | 15.58 | 15.56 | 9.84 | 9.80 | −37 % |
| Thin lines, pan by fractions of a pixel: change | 16.70 | 18.55 | 13.84 | 10.01 | −46 % |
| Cables with their own motion, by fractions of a pixel: change | 5.33 | 5.44 | 4.37 | 4.43 | −19 % |
| Fine stripes on a moving object: change | 1.62 | 3.46 | 2.26 | 2.13 | −39 % |
| Railing bars: change | 1.038 | 1.025 | 0.346 | 0.341 | −67 % |
| Background in a pan: change | 0.212 | 0.264 | 0.233 | 0.225 | −15 % |
| Foliage: change | 8.80 | 10.87 | 11.02 | 11.00 | +1 % |
| Ghost outline behind a moving object: error | 4.87 | 7.49 | 5.39 | 5.37 | −28 % |
| Areas just uncovered: PSNR, dB | 33.67 | 31.87 | 33.68 | 33.70 | +1.82 dB |
| Brightness of the wires (true: 199.6) | 191.3 | 176.0 | 176.0 | 175.8 |  |

**A real game.** Six recordings of CONTROL Resonant's inputs (2258x1270 → 3840x2160) were replayed through `medium`, as it was in 0.0.1, and through the build without the rules, which was beta 3's picture. Thin things with their own motion, mostly hanging cables, changed 30 to 45 % less from frame to frame in five
of them, and 8 % less in a fast turn. `quality` was not measured this way: the recordings no longer existed.

## Closeness to the truth in motion

PSNR against the true picture in dB and, in brackets, the error of the finest detail (0 = the same as the truth). 1080p → 4K, sharpening off. The scenes marked *held out* played no part in choosing the rules. They were run only once the choice was made.

| Scene | AMD 4.1.2 | `fast` | `medium` | `quality` | `quality` − `medium` |
|---|--:|--:|--:|--:|--:|
| Slow pan, fractions of a pixel | 30.10 (0.749) | 29.30 (0.820) | 29.43 (0.813) | 30.24 (0.750) | +0.80 dB |
| Fast pan, fractions of a pixel | 31.59 (0.766) | 31.10 (0.822) | 31.23 (0.813) | 31.90 (0.758) | +0.67 dB |
| The same with thin lines | 23.86 (0.524) | 20.07 (0.734) | 23.47 (0.592) | 25.73 (0.477) | +2.26 dB |
| 3D: walk | 29.73 (0.721) | 29.34 (0.746) | 29.20 (0.737) | 29.28 (0.726) | +0.07 dB |
| 3D: turn | 31.43 (0.672) | 30.53 (0.728) | 30.71 (0.722) | 30.79 (0.710) | +0.08 dB |
| 3D: sideways | 28.61 (0.745) | 28.36 (0.769) | 28.44 (0.750) | 28.53 (0.740) | +0.09 dB |
| 3D: creeping | 30.73 (0.670) | 29.95 (0.719) | 30.04 (0.722) | 30.16 (0.707) | +0.13 dB |
| 3D: standing still | 31.66 (0.637) | 30.02 (0.712) | 30.22 (0.709) | 30.33 (0.697) | +0.11 dB |
| 3D: fast walk | 31.37 (0.587) | 30.00 (0.659) | 30.05 (0.650) | 30.07 (0.637) | +0.02 dB |
| 3D: backwards | 30.61 (0.727) | 30.05 (0.764) | 29.83 (0.770) | 29.92 (0.758) | +0.09 dB |
| 3D: another turn | 30.46 (0.707) | 29.77 (0.744) | 29.79 (0.733) | 29.89 (0.722) | +0.10 dB |
| 3D: tilt | 29.87 (0.741) | 29.43 (0.770) | 29.33 (0.769) | 29.42 (0.759) | +0.09 dB |
| 3D: sprint | 28.95 (0.682) | 28.29 (0.718) | 28.34 (0.699) | 28.36 (0.692) | +0.02 dB |
| 3D: very fast turn | 33.33 (0.672) | 32.51 (0.727) | 32.53 (0.727) | 32.65 (0.712) | +0.12 dB |
| 3D, *held out*: walk | 29.34 (0.722) | 28.90 (0.753) | 28.83 (0.736) | 28.88 (0.727) | +0.05 dB |
| 3D, *held out*: walk and turn | 28.96 (0.744) | 28.66 (0.767) | 28.74 (0.747) | 28.81 (0.738) | +0.07 dB |
| 3D, *held out*: run | 29.85 (0.693) | 29.27 (0.728) | 29.21 (0.719) | 29.25 (0.710) | +0.04 dB |
| 3D, *held out*: walk and look up | 29.32 (0.745) | 28.82 (0.772) | 28.69 (0.766) | 28.73 (0.759) | +0.05 dB |
| 3D, *held out*: creeping | 30.63 (0.687) | 29.82 (0.727) | 29.66 (0.737) | 29.72 (0.726) | +0.05 dB |
| 3D, *held out*: standing still | 31.36 (0.620) | 29.84 (0.696) | 29.93 (0.697) | 29.96 (0.690) | +0.03 dB |

- **Pans by fractions of a pixel** are where `quality` gains the most: reading the history between its pixels is what blurs `medium`.
- **In the 3D scenes** AMD's finer network grid is clearly ahead. Against `fast`, `quality` gains up to 0.3 dB, most when the camera stands, creeps or turns. When it walks it can fall behind, by 0.14 dB at worst. `medium` is 0.23 dB behind `fast` at worst. Against beta 3 the worst case of `quality` is still 0.05 dB: beta 4 raised `fast` there by up to 0.4 dB.

## What each detail rule adds

`medium` with one detail rule turned on at a time. Sharpening is on, because `LoneDots` needs it, so these numbers are not comparable with the tables above.

| | `medium` | + `FineHistory` | + `Renew` | + `Trust` | + `LoneDots` | `quality` |
|---|--:|--:|--:|--:|--:|--:|
| Sample: PSNR, dB | 35.74 | 35.90 | 35.84 | 35.76 | 35.74 | 36.03 |
| Sample: detail | 0.609 | 0.658 | 0.673 | 0.601 | 0.613 | 0.714 |
| Sample: detail error | 0.695 | 0.675 | 0.684 | 0.694 | 0.695 | 0.663 |
| Sample: specks | 13.1 | 11.4 | 16.0 | 12.3 | 12.3 | 12.7 |
| Slow sub-pixel pan: PSNR, dB | 29.72 | 30.46 | 29.80 | 29.70 | 29.73 | 30.58 |
| The same with thin lines: PSNR, dB | 24.02 | 25.88 | 24.04 | 24.08 | 24.03 | 26.02 |
| 3D walk: PSNR, dB | 29.27 | 29.31 | 29.31 | 29.26 | 29.29 | 29.35 |
| Thin wires, slow pan: change | 3.47 | 3.47 | 3.47 | 3.44 | 3.49 | 3.46 |

## What the rules cost

| | Mode | `fast` | `medium` | `quality` | AMD 4.1.2 |
|---|---|--:|--:|--:|--:|
| Harness time at 4K, ms | Performance | 1.883 | 1.966 | 2.047 | 3.920 |
| Harness time at 1440p, ms | Performance | 0.873 | 0.904 | 0.946 | 1.702 |
| Frame after a sudden drop of light: too bright by (of 255) | Performance | 0.317 | 0.560 | 0.565 | 0.416 |
| Lag behind a fade in a pan, mid gray (frames) | Balanced | 1.32 | 1.38 | 1.40 | 1.22 |
| Dark wires with their own motion: error (of 255) | Performance | 57.34 | 59.41 | 59.62 | 58.32 |
| Dark wires with their own motion: specks (per million) | Balanced | 94.06 | 58.49 | 62.26 | 352.0 |
| Railing with the gaps between its bars: PSNR (dB) | Performance | 36.78 | 36.36 | 36.34 | 36.74 |
| Cables that drift by fractions of a pixel: error (of 255) | Performance | 6.90 | 9.07 | 9.03 | 6.75 |
| Sudden drop of light in a pan: specks (per million) | Performance | 118.7 | 376.2 | 373.4 | 163.2 |
| 3D: backwards: PSNR (dB) | Performance | 30.05 | 29.83 | 29.92 | 30.61 |
| 3D sprint: specks (per million) | Performance | 424.6 | 546.3 | 553.1 | 553.3 |

These are the main things that got worse, each in the mode where it got worse most. Also:

- Against `fast`, 41 of 318 values in the synthetic scenes are more than 5 % worse with `quality` (PSNR: 0.05 dB), 149 better and 128 the same. In the 14 other 3D scenes it's 14 of 154 worse, 39 better and 101 the same. Most of the worse ones are specks.
- Against `medium`, one of the 318 is more than 5 % worse with `quality`: the specks around dark wires with their own motion in 4K Balanced (+6.4 %). 69 are better and 248 the same.
- In four of the six CONTROL recordings `medium` had 9 to 30 % more isolated specks (single pixels far from what the samples and the history show) than the build without rules. In the other two it had 53 and 23 % fewer.
- Bright wires with their own motion (a scene added for beta 4, not in the data files) are steadier with the rules, but darker: they change by 23.1 levels per frame with `quality` and 43.2 with `fast`, and their brightness is 131.3 and 148.2 (true: 199.6).

**By eye:** in play, the author found `medium` similar to the build without the rules, and later "perhaps a bit smoother". `quality` has not been judged in games yet.

## From beta 3 to beta 4

Beta 4 keeps a bright line of the old picture if it is at least five pixels long, where beta 3 cut it out. `fast` does the same. `medium` and `quality` don't use it: their `ThinHistory` already keeps thin lines, bright or dark. Adding beta 4's test to them
moved one of 484 values in the synthetic scenes by more than 5 %, so it was left out, and their picture is exactly that of 0.1.0.

| 1080p → 4K | Beta 3 | Beta 4 (= `fast`) | `medium` | `quality` | AMD 4.1.2 |
|---|--:|--:|--:|--:|--:|
| Thin wires, slow pan: change | 16.10 | 4.94 | 2.81 | 2.80 | 2.94 |
| Thin wires, fast pan: change | 16.11 | 6.34 | 5.06 | 5.04 | 3.92 |
| Dark wires with their own motion: change | 32.44 | 32.44 | 23.03 | 22.95 | 34.56 |
| Ghost outline behind a moving object: error | 6.14 | 6.33 | 4.03 | 4.02 | 4.05 |
| Brightness of the wires (true: 199.6) | 140.2 | 180.4 | 182.5 | 182.3 | 189.6 |
| 3D sprint: specks (per million) | 416.5 | 424.6 | 546.3 | 553.1 | 553.3 |

Against beta 3, 18 of 484 values are more than 5 % worse with beta 4 (PSNR: 0.05 dB) and 57 better. Most of the worse ones are specks, above all in 3D scenes.

## Limits

- One card, one driver, one system. Other cards, Windows and OptiScaler were not tested.
- One real scene (AMD's sample) and synthetic ones made with its textures. CONTROL Resonant is the only game measured, and only with the `medium` of 0.0.1.
- Not measured: NoExcuse-SR in the synthetic scenes, HDR (sRGB and PQ input goes to the `exact` DLL), outputs above 4K, the Lite model with the rules, dynamic resolution, long sessions.
- The tools and scenes behind these numbers are not published yet.
