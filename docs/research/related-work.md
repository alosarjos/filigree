# Related work

What the projects behind and around Filigree tried, and what they learned from it. The dates and numbers come from their commits, notes and documentation, read on December 22 and 23, 2026. **The measurements in the tables are the authors' own.** Eight of the entries were checked against
the commits. All dates are from 2026.

## cyboman's FSR 4 builds

[fsr4-shader-performance-overrides](https://github.com/zgauthier2000/fsr4-shader-performance-overrides) (GPL-2.0-or-later) is the project Filigree is built on. Its main decisions about picture and speed:

| Date | Commit | Problem | Solution | Effect | Fate |
|---|---|---|---|---|---|
| 10-04 | `eafddad` | wires flicker | at least 0.8 trust in the history | steadier wires, but smears | rejected |
| 10-06 | `4d576c3` | cost of the network | run it every other frame ("lossy") | 2.91 → 2.09 ms | kept in the lossy build. Not used here |
| 10-06 | `6848908` | old picture stays on uncovered areas | limit the history to the 3x3 new samples, widened by half | uncovered 29.2 → 33.1 dB | kept, later narrowed |
| 10-09 | `3a2f759` | speed | remove most of the heavy weights | 0.25 to 0.71 dB lost for 2 % | reverted |
| 10-10 | `4e05aad` | thin detail dies at rest | no limit at rest | wire flicker 58.6 → 16.9 | kept |
| 10-11 | `0d6166e` | shimmer on flat areas | ignore very small changes | change 0.094 → 0.056 | kept in the lossy build. Here it made fades lag |
| 10-11, 10-13 | `65dd72d`, `a543776`, `4cf6f07` | the limit kills wires, no limit leaves ghosts | full limit only beside different motion | ghosts 6.06 → 2.57, wire brightness 52.9 → 76.7 | kept. The idea behind `ThinHistory` |
| 10-11, 10-12 | `5a81d9d`, `4258f47` | fireflies, blobs in rain | rules for lone samples | 7,786 → 73 per million | kept in the lossy build |
| 10-19 | `b1ed1f1`, `69cc9b9` | foliage flickers with skipped frames | train 6 of the 12 passes again | foliage 17.9 → 12.2, but other scenes got worse | kept, and repaired over the next month |
| 12-01 | `d2d47ac` | cost of AMD's grid | the beta: network on a third of the output, own final pass | +0.86 dB over lossy, 77 % fewer specks | kept. **The base of Filigree** |
| 12-04 | `b4523bd` | bandwidth | history with 10 bits per channel | 6 % faster, −0.03 dB on average, −0.15 dB in the dark | the beta's default (`FastHistory`) |
| 12-05 | `7f6b851` | dark line at the edge, cost of the filter | history limited at the edge, separable weights | final pass 1 to 5 % faster | kept. The commit Filigree starts from |

Also measured and dropped there: sharpening inside the final pass, 16-bit floats and matrix instructions (slower with Mesa), and a single bilinear read of the history (0.2 to 2.6 dB softer).

cyboman's own comparison on 14 game clips at 4K, on the same kind of card:

| Build | Time | PSNR | Specks per frame |
|---|--:|--:|--:|
| beta, Full, automatic grid | 1.92 ms | 38.80 dB | 131 |
| beta, Full, grid 2.5 | 2.45 ms | 38.92 dB | 198 |
| lossy | 2.20 ms | 38.79 dB | 212 |
| AMD Lite | 1.99 ms | 38.95 dB | 257 |
| AMD 4.1.2 | 4.90 ms | 39.11 dB | 338 |
| DLSS preset K | 3.88 ms | 38.46 dB | 702 |

This agrees with what was found here: a sharper picture tends to have more specks, and AMD's has more than the beta's.

## NoExcuse-SR

[NoExcuse-SR](https://github.com/versodv/noexcuse-sr) by versodv replaces AMD's shaders with ones derived from the more precise FP8 weights of the RDNA 4 model. Its licence reserves all rights. **Filigree contains none of its code, shaders or data**; only its published notes were read, and a
build made from its source was measured for the comparison.

| Date | Version | Problem | Solution | Effect | Fate |
|---|---|---|---|---|---|
| 12-16 | v1.0.0 | 8-bit rounding loses detail | weights rounded per channel from the FP8 ones | +1.06 to +1.56 dB against the FP8 picture | kept |
| 12-17 | v2.0.0 | the last weights are the coarsest | the last set of weights in 16-bit floats | postpass 0.379 → 0.252 ms | kept in `FSR4+` |
| 12-17 | v2.1.0 | speed | `FSR4-`: half the grid's width | −32 to −41 % time | kept |
| 12-18 | v2.1.2 | rounding | rounding chosen on recorded data (GPTQ) | up to +0.68 dB at no cost | kept |
| 12-21 | v2.2.0 | small grids shimmer on foliage | more trust in the history on edges with contrast | shimmer at rest 0.67 → 0.08 % | kept, the method is not published |

## Where they disagree

| Question | cyboman | NoExcuse-SR | Found here |
|---|---|---|---|
| More history on detail with contrast? | no, it smears | yes, their largest gain on small grids | only where depth confirms the surface and the samples agree (`Trust`), and never on lines |
| Where is the picture lost? | in the grid and in the limit on the history | in the rounding of the weights | in how the final pass reads the history, and in how far it trusts it |
| Train again? | yes, at the price of weeks of side effects | no, only better rounding | the last layers gain +0.09 dB. Not used |

## AMD and NVIDIA

NVIDIA publishes the inputs, the rules of integration and known failures of DLSS, but not how the network holds thin detail. Statements marked (V) are the vendor's own.

| Technique | Source | In Filigree |
|---|---|---|
| Locks on thin lines that skip the limit on the history (V) | AMD [FSR 2](https://github.com/GPUOpen-Effects/FidelityFX-FSR2), [FSR 3.1](https://github.com/GPUOpen-LibrariesAndSDKs/FidelityFX-SDK/blob/v1.1.4/docs/techniques/super-resolution-upscaler.md) | `ThinHistory`, `LineLock` |
| Taking less of the new frame when the history is near its limit | Brian Karis, [High Quality Temporal Supersampling](https://de45xmedrsdbp.cloudfront.net/Resources/files/TemporalAA_small-59732822.pdf) (2014) | the starting point of `Steady` |
| A long jitter sequence and a negative mip bias (V) | NVIDIA [DLSS programming guide](https://github.com/NVIDIA/DLSS/blob/main/doc/DLSS_Programming_Guide_Release.pdf) §3.7 | up to the game |
| Motion vectors that cover thin wires. Without them wires can vanish or leave ghosts (V) | the same, §3.6.4 and §3.15 | up to the game. `Outlines` repairs part of it |
| A transformer that looks at the whole frame and at several frames (V) | NVIDIA [DLSS 4](https://research.nvidia.com/labs/adlr/DLSS4) | out of reach without a new network |
| Training in linear light instead of a logarithmic scale (V) | NVIDIA [DLSS 4.5](https://www.nvidia.com/en-us/geforce/news/dlss-4-5-dynamic-multi-frame-gen-6x-2nd-gen-transformer-super-res/) | FSR 4 works on a logarithmic scale. Changing it means training everything again |

No published numeric comparison of flicker between DLSS 4.5 and FSR 4.1 was found.
