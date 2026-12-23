# 1. Speed: beta 3 with faster model passes

*December 12, 2026. Outcome: the `fast` version.*

The question was whether cyboman's beta 3 could run faster without changing a single pixel. Two changes came out of it. Both are in every version of Filigree.

## Result

| | cyboman's release | Filigree `fast` | |
|---|--:|--:|--:|
| Harness, 1080p → 4K | 1.936 ms | **1.869 ms** | −3.4 % |
| Harness, 720p → 1440p | 0.882 ms | **0.870 ms** | −1.4 % |
| AMD's sample, upscaler | 1.96 ms | **1.90 ms** | −3 % |
| AMD's sample, frame rate | 146.7 FPS | **147.9 FPS** | +0.8 % |
| Picture | | bit-identical at 4K and 1440p | |

These are the numbers of that day. The current ones, measured next to the other versions, are in [BENCHMARKS.md](../BENCHMARKS.md).

## What changed

**The model passes of `exact`.** cyboman's `exact` build has rewritten versions of eight of the network's twelve passes. The beta didn't use them yet. They compute the same integers, so they could be put in as they are. Nearly all of the gain comes
from pass 11.

**Version descriptors.** Some games, Cyberpunk 2077 among them, chain a version descriptor when they create the upscaler. The beta didn't know it and handed the whole context to the `exact` DLL, which costs two thirds more. It now keeps its own
passes, and descriptors it really doesn't know still go to `exact`.

## Where the time goes

GPU time per pass in AMD's sample at 4K Performance, in microseconds per frame. The passes were timed one at a time.

| Pass | Release | `fast` | Difference |
|---|--:|--:|--:|
| Final pass | 494.3 | 495.1 | +0.8 |
| Prepass | 207.1 | 206.3 | −0.8 |
| Heads | 163.0 | 163.3 | +0.3 |
| Network pass 11 | 137.6 | **87.2** | **−50.4** |
| Network pass 1 | 132.0 | 129.6 | −2.4 |
| Network pass 2 | 129.6 | 127.2 | −2.4 |
| Network pass 12 | 128.3 | 126.1 | −2.2 |
| Sharpening | 96.5 | 96.2 | −0.3 |
| Network pass 9 | 84.5 | 82.3 | −2.2 |
| Network passes 4, 5, 10 | 187.6 | 185.1 | −2.5 |
| Network passes 7, 8 | 110.8 | 110.7 | −0.1 |
| Network pass 3 | 24.1 | 24.0 | −0.1 |
| Other (depth, exposure, clears) | 40.7 | 40.4 | −0.3 |
| **Total** | **1936.1** | **1873.5** | **−62.6** |

The final pass is the most expensive one, because it is the only one that runs at full output size. The network takes less than half of the time.

## What was tried and dropped

All at 4K in the harness, against 1.87 to 1.88 ms.

| Idea | Measured | Why not |
|---|---|---|
| Not clearing the network's buffers | −2.7 µs, wrong picture | The clears cost nothing |
| Fewer barriers between passes | −53 µs, wrong picture | Every barrier guards a real dependency from one pass to the next |
| Other thresholds for the dilated-depth passes | +4 to +15 µs | The existing threshold is right |
| Reusing descriptor tables | CPU 75 → 13 µs per frame, GPU +13.6 µs | Games are limited by the GPU at 4K, and the game's own resources may go away |
| Final pass with 32-wide waves | +40 µs | Slower on RDNA 3 |
| Heads with 32-wide waves | +84 µs | Slower |
| Other workgroup shapes in the final pass (16×4, 32×2, 16×16) | +3 to +10 µs | 8×8 is best |

The compiled final pass uses 84 vector registers with no spills, and 661 of its 892 instructions are vector arithmetic. So it is limited by arithmetic, and without changing its math there is nothing left to gain.

## The `Grid` setting

cyboman's ini lets the network run on a finer grid than a third of the output. It was measured as an alternative way to a better picture:

| Setting | Upscaler | PSNR | Detail |
|---|--:|--:|--:|
| `Grid=auto` (3) | 1.90 ms | 35.62 dB | 0.608 |
| `Grid=2.5` | 2.42 ms | 35.72 dB | 0.682 |
| `Grid=2.25`, `FastHistory=0` | 2.99 ms | 35.77 dB | 0.720 |
| cyboman `exact` | 3.26 ms | 35.96 dB | 0.821 |

A grid of 2.5 costs 0.5 ms and gives +0.10 dB. The rules of [`medium`](2-motion.md) and [`quality`](3-detail.md) together give +0.41 dB for a third of that time.
