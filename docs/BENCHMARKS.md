# Benchmarks

Every number here, in the README and in the charts is in [`data/benchmarks.json`](data/benchmarks.json); `scripts/charts.py` draws the charts from it.

## Setup

| | |
|---|---|
| Card | Radeon RX 7800 XT (RDNA 3), Mesa 26.3.2 (RADV) |
| System | Arch Linux, linux-zen 7.3.9, Proton Wineland 11.0-20261217 (sessions A and B) |
| Versions | AMD `amd_fidelityfx_upscaler_dx12.dll` 4.1.2.4555 (FidelityFX SDK 2.4.0); cyboman `beta-lossy-2026-12-05` (beta 3 and its `exact` DLL); NoExcuse-SR v2.2.3, built from source |
| Not used | Frame generation, OptiScaler, frame skipping (`Skip=0`) |

The rows come from three sessions:

| Session | Date | Rows |
|---|---|---|
| A | 2026-12-22 | AMD, `exact`, NoExcuse-SR; the quality of beta 3 |
| B | 2026-12-22, same setup | fsr4-override; all the motion tests |
| C | 2026-12-12, Proton Wineland 20261211-hf1 | the speed of beta 3 |

Sessions A and B both measured the build that came before the motion rules, and agree on it: 148.4 and 148.3 FPS, 1.91 ms in both, 35.62 dB in both, and a tPSNR of 32.61 and 32.65 dB.

## Speed and picture in AMD's FSR sample

1920x1080 → 3840x2160 (Performance), camera moving, sharpening at 0.8 in every variant.

| Variant | FPS | Upscaler, ms | Harness 4K, ms | Harness 1440p, ms | PSNR, dB | tPSNR, dB | Detail | Session |
|---|--:|--:|--:|--:|--:|--:|--:|:-:|
| AMD FSR 4.1.2, official (INT8) | 110.0 | 4.21 | 3.914 | 1.696 | 35.96 | 32.96 | 0.822 | A |
| cyboman `exact` | 123.0 | 3.26 | 3.111 | 1.379 | 35.96 | 32.96 | 0.822 | A |
| cyboman beta 3, Full model | 146.7 | 1.96 | 1.936 | 0.882 | 35.62 | 32.61 | 0.608 | C, quality A |
| NoExcuse-SR `FSR4+` | 119.6 | 3.50 | 3.146 | 1.416 | 36.08 | 33.09 | 0.782 | A |
| NoExcuse-SR `FSR4-` | 136.9 | 2.46 | 2.213 | 1.070 | 35.17 | 32.22 | 0.570 | A |
| NoExcuse-SR `FSR4- Lite` | 145.8 | 2.03 | 1.776 | 0.908 | 34.96 | 32.02 | 0.528 | A |
| **fsr4-override** | **146.5** | **1.99** | **1.968** | **0.905** | **35.74** | **32.77** | **0.603** | B |

- **FPS and upscaler time** are the sample's frame rate and the GPU time of the upscaler in it. Session A gives the median of three interleaved rounds; beta 3 is the mean of two runs (146.8 and 146.6 FPS).
- **Harness** is a small DirectX 12 program that feeds the DLL the same synthetic frames every time and reads GPU timestamps around `ffxDispatch`: the median of 300 frames, with the variants interleaved.
  4K is 1080p → 4K, 1440p is 720p → 1440p.
- **PSNR** compares 15 frames of a repeatable camera move with the same frames in NativeAA (no upscaling).
- **tPSNR** does the same with the difference between each frame and the one before, so it reacts to flicker and trails.
- **Detail** is the mean strength of fine edges (the Laplacian of brightness) relative to the reference: 1 = as sharp, less = softer.

How to read it:

- **AMD's picture is the better one.** This build is 0.22 dB below it and keeps 0.603 of the fine detail instead of 0.822. What it offers is the speed.
- **`exact` and AMD's 4.1.2 give the same picture**: the hashes of their harness frames are identical.
- **Beta 3's quality values** were measured on a build with cyboman's faster `exact` model passes. Its frames are bit-identical to the release.
- **The reference favors AMD's model.** NativeAA was rendered with `exact`. NoExcuse-SR starts from other weights, so a small gap in PSNR alone doesn't prove a worse picture.
- **NoExcuse-SR's `FSR4+` and `Lite`** came out one frame late in the captures. Their frames were paired with the matching ones before scoring.
- A repeated capture changes PSNR by 0.01 dB at most.

## Thin detail in motion

Synthetic scenes whose true picture is known: 40 frames each, the last 8 scored. *Change* is how much a detail changes from one frame to the next once its motion is taken out, in levels of 255. The true picture
has none, so less is steadier. AMD's column was measured with `exact`.

**1080p → 4K (Performance)**

| Scene | AMD 4.1.2 | Beta 3 | fsr4-override | Against beta 3 |
|---|--:|--:|--:|--:|
| Thin wires, slow pan: change | 2.94 | 16.10 | 2.81 | −83 % |
| Thin wires, fast pan: change | 3.93 | 16.11 | 5.06 | −69 % |
| Dark wires against the sky: change | – | 13.90 | 6.52 | −53 % |
| Dark wires with their own motion: change | 34.6 | 32.44 | 23.03 | −29 % |
| Fine stripes on a moving object: change | 1.23 | 5.44 | 3.96 | −27 % |
| Railing bars: change | 0.581 | 0.617 | 0.255 | −59 % |
| Background in a pan: change | 0.190 | 0.314 | 0.242 | −23 % |
| Ghost outline behind a moving object: error | 4.05 | 6.14 | 4.03 | −34 % |
| Areas just uncovered: PSNR, dB | 33.16 | 31.82 | 32.59 | +0.77 dB |
| Brightness of the wires (true: 199.6) | 189.6 | 140.2 | 182.5 | |

**4K Balanced**

| Scene | AMD 4.1.2 | Beta 3 | fsr4-override | Against beta 3 |
|---|--:|--:|--:|--:|
| Thin wires, slow pan: change | 3.66 | 9.44 | 3.24 | −66 % |
| Thin wires, fast pan: change | 4.02 | 10.60 | 3.83 | −64 % |
| Dark wires against the sky: change | – | 9.03 | 4.68 | −48 % |
| Dark wires with their own motion: change | – | 15.56 | 9.84 | −37 % |
| Fine stripes on a moving object: change | 1.62 | 3.45 | 2.27 | −34 % |
| Railing bars: change | 1.038 | 1.021 | 0.345 | −66 % |
| Background in a pan: change | 0.212 | 0.264 | 0.232 | −12 % |
| Ghost outline behind a moving object: error | 4.87 | 6.96 | 5.37 | −23 % |
| Areas just uncovered: PSNR, dB | 33.67 | 32.39 | 33.68 | +1.29 dB |
| Brightness of the wires (true: 199.6) | 191.3 | 165.0 | 176.0 | |

**A real game.** Six recordings of CONTROL's inputs (2258x1270 → 3840x2160) were replayed through this build and the one without the rules. Thin things with their own motion, mostly hanging cables,
changed 30 to 45 % less from frame to frame in five of them, and 8 % less in a fast turn.

## What the motion rules cost

"Without the rules" is the same source before they were added. Its picture is bit-identical to beta 3.

| | Mode | Without the rules | fsr4-override |
|---|---|--:|--:|
| Harness time at 4K | Performance | 1.872 ms | 1.968 ms |
| First frame after a sudden drop of light: too bright by (of 255) | Performance | 0.314 | 0.560 |
| Lag behind a fade in a pan, mid gray (frames) | Balanced | 1.322 | 1.382 |
| Dark wires with their own motion: error (of 255) | Performance | 57.34 | 59.42 |
| Railing with the gaps between its bars: PSNR, dB | Performance | 36.78 | 36.36 |
| Foliage flicker (of 255) | Balanced | 10.87 | 11.02 |

These are the main things that got worse, each in the mode where it got worse most. Also:

- In the sample the rules take detail from 0.608 to 0.603.
- In four of the six CONTROL recordings there are 9 to 30 % more isolated specks (single pixels far from what the samples and the history show). In the other two there are 53 and 23 % fewer.

**By eye:** in play, the author found the build similar to the one without the rules, and later "perhaps a bit smoother". The gain is measurable, but don't expect a dramatic difference.

## Limits

- One card, one driver, one system. Other cards, Windows and OptiScaler were not tested.
- One real scene (AMD's sample) and synthetic ones. CONTROL is the only game measured.
- Not measured: NoExcuse-SR in the motion scenes, HDR (sRGB and PQ input goes to the `exact` DLL), outputs above 4K, the Lite model with the motion rules, dynamic resolution, long sessions.
- The tools and scenes behind these numbers are not published yet.
