# 2. Motion: thin detail that stays

*December 22, 2026. Outcome: the `medium` version, first published as fsr4-override 0.0.1. Two of its rules were [changed on December 23](#the-fix-for-3d-walks); the numbers before that section are those of 0.0.1.*

The complaint that started it: hanging cables in CONTROL Resonant that sparkle when the camera moves. The goal was less flicker on thin detail for at most 0.1 ms at 4K. [HOW-IT-WORKS.md](../HOW-IT-WORKS.md) explains the pipeline that this page talks about.
*Change* is how much a detail changes between frames once its motion is taken out, in levels of 255. All percentages are against the same source without the rules (`fast` in 0.1.0, the picture of beta 3), 1080p → 4K unless noted.

## Finding the cause

The final pass was rebuilt in Python from recorded data (it matches the GPU to 0.12 levels on average, 10 at worst). Then one stage at a time was replaced by the best value it could possibly have, and the picture was measured again on the thin detail:

| Stage replaced | Light wires, 1080p output: change / PSNR | Moving scene: change / PSNR |
|---|--:|--:|
| nothing | 4.98 / 16.33 dB | 4.15 / 20.00 dB |
| no limit on the history | 3.99 / **19.01 dB** | 4.15 / 20.00 dB |
| no minimum share for new samples | 4.17 / 16.28 dB | 3.99 / – |
| both of the above | **3.01** / 18.96 dB | – |
| perfect trust per pixel | 11.47 / 18.79 dB | 1.53 / 27.60 dB |
| no limit, perfect trust | 2.67 / 27.47 dB | – |
| perfect filter for the new samples | 2.83 / 17.74 dB | 0.65 / 36.49 dB |
| history read without loss | 4.91 / 16.34 dB | – |

- **Wires that move with their background are limited by the history clamp.** On frames where no sample hits the wire, the clamp cuts it out of the history. AMD's pass has no clamp and is steady there.
- **Wires that move against their background are limited by the network and by the motion vectors.** Where no sample hits the wire, the pixel gets the background's motion and reads the history from the wrong place. AMD's build has the same problem: a
  change of 34.6, against 32.4.
- **Just-uncovered areas** are limited by the trust, because the coarse grid can't see where the uncovered band starts.

The last line of the table turned out to be misleading. These scenes move by whole pixels, where reading the history costs nothing. [The detail round](3-detail.md) found that this read was the largest loss of sharpness in normal motion.

## Each rule on its own

"Wires" move with the background, "sky" is dark wires on a bright sky, "own" is dark wires with their own motion.

| Rule | Wires | Sky | Own | Other effects | |
|---|--:|--:|--:|---|---|
| Limit the history only beside different motion | −72 % | −31 % | −1 % | background +0.34 dB, nothing worse | **kept** (`ThinHistory`) |
| No limit anywhere | −72 % | −31 % | −2 % | just-uncovered areas −0.3 dB | dropped |
| No trust where last frame's depth shows something nearer | 0 | 0 | 0 | uncovered +0.84 dB, ghost outline −25 % | **kept** (`Uncovered`) |
| The same with half the trust | 0 | 0 | 0 | uncovered +0.67 dB, ghost outline −14 % | dropped |
| Show part of the new frame one frame later | −6 pt | −7 pt | −3 pt | background change −24 %, fades lag 5 % longer | **kept** (became `Steady`) |
| Trust only where the samples missed a stored line | 0 | −19 pt | −6 % | uncovered −0.6 dB | **kept** (became `LineLock`) |
| Ignore very small changes | −72 to −74 % | −31 % | 0 | calmer at rest, but mid grays lag 6 to 47 % longer behind a fade | dropped |
| No minimum share for new samples | −14 % | – | −5 % | background −0.9 dB | dropped |
| More trust on all thin detail | −5 pt | −18 pt | 0 | wires 13 points too dim, fine stripes +23 % | dropped |
| The same beside other motion too | −6 pt | −26 pt | −33 % | fine stripes +31 %, wire error +21 % | dropped |
| Filter 15 % wider or narrower | ±3 pt | ±3 pt | −10 / +6 % | railing +27 / −7 %, foliage +5 / −2 % | dropped (a trade) |

*pt* = percentage points on top of the first rule, which those runs include.

## Getting it under 0.1 ms

| Version | Harness 4K | AMD's sample | |
|---|--:|--:|---|
| All tests in the final pass | +0.274 ms | – | too slow |
| A mask per 8×8 block, two shader paths | +0.067 ms | +0.32 ms | in a real picture nearly every block has thin detail |
| A mask per pixel | +0.102 ms | +0.18 ms | too slow, and three times the stray specks |
| **Last frame's depth kept in a small texture** | **+0.096 ms** | **+0.08 ms** | the final form |

Knowing what the history shows at a place replaced most of the guessing, so the final form is the cheapest one in a real picture and leaves fewer specks.

## Tried and dropped along the way

| Idea | Result |
|---|---|
| Trust of 0.92 on outlines with their own motion | cables 57 % steadier, but 1046 stray specks per million pixels |
| 0.8 instead of 0.7 | cables −46 % instead of −35 %, specks 490 instead of 346 |
| Outlines found by motion alone | a character stayed dark in a fast turn after the haze over it changed. Fixed with a depth step and a check of the light |
| `Outlines` in very fast turns | rough edges at 100 to 300 pixels per frame, so it is off above 1/60 of the picture |
| `LineLock` after one frame, or after three | rain leaves 114 % longer trails without confirmation, 11 % after one frame. After three, the gain on dark wires is smaller |
| A tighter limit on the history | no gain, dark wires worse |
| `Steady` by contrast alone | up to 18 % more lag behind fades |

## Result

| | Limit | Measured | |
|---|---|---|---|
| All rules off | bit-identical | bit-identical at 4K and 1440p | pass |
| Harness 4K / 1440p | +0.10 / +0.05 ms | +0.096 / +0.038 ms | pass |
| Wires: slow / fast / sky / own motion | −15 % | −83 / −69 / −53 / −29 % | pass |
| Railing | −15 % | −59 %, in a pan −17 % | pass |
| Just-uncovered areas | not lower | +0.77 dB, and −0.011 dB in one scene | one miss by 0.01 dB |
| Sample: PSNR / tPSNR / detail | – | +0.12 dB / +0.12 dB / 0.608 → 0.603 | pass |
| Worst side effect | +5 % | fades in a pan lag 4.5 % longer | pass |

## What these scenes did not show

The scenes of this round were pans and moving objects. The 3D scenes of the next round, with perspective, were at first only used to compare new builds with `medium`. When `fast` was finally run on them too, on December 23, it was **closer to the true picture than
`medium` wherever the camera walks, runs or tilts**, and had fewer specks. PSNR in dB and, in brackets, specks per million, 1080p → 4K, sharpening off:

| | walk | fast walk | tilt | sprint | standing still |
|---|--:|--:|--:|--:|--:|
| `fast`: no rules | 29.23 (350) | 29.93 (492) | 29.40 (276) | 28.28 (416) | 29.87 (237) |
| **`medium` 0.0.1** | 28.84 (425) | 29.77 (555) | 28.95 (402) | 27.93 (716) | 30.17 (327) |
| `medium` without `ThinHistory` | 28.76 (410) | 29.70 (535) | 28.92 (397) | 27.94 (693) | 29.89 (303) |
| `medium` without `Uncovered` | 28.92 (406) | 29.63 (517) | 28.96 (375) | 27.85 (725) | 30.15 (314) |
| `medium` without `LineLock` | 28.85 (409) | 29.79 (521) | 28.96 (402) | 27.94 (687) | 29.98 (247) |
| `medium` without `Steady` | 29.15 (382) | 29.99 (520) | 29.25 (326) | 28.18 (570) | 30.24 (310) |
| `medium` without `Outlines` | 28.96 (408) | 29.87 (597) | 29.23 (361) | 28.32 (591) | 30.18 (327) |

- **`Steady` and `Outlines` cause most of it.** Without one of them, 0.1 to 0.4 dB come back in the four scenes with a moving camera. The likely reasons: `Steady` shows a change one frame late, and in a walk something changes everywhere. `Outlines` was made for things with their own
  motion, but when the camera moves forward everything near moves against what is behind it, so it also acts around leaves and mesh.
- **What the rules buy there** is little: thin things change 3 to 14 % less from frame to frame in those four scenes. When the camera stands still, `medium` is ahead of `fast`.

So the rules were worth the most in pans and around thin things that move by themselves, and cost accuracy in a walk.

## The fix for 3D walks

The parts of both rules were tried one by one on the five scenes above, on top of `quality`:

- **`Outlines` does two things.** Following the motion of the nearer thing helps in a walk too (0.08 to 0.13 dB). What hurt was the other part, trusting the history by at least 0.7: without it, 0.22 to 0.49 dB came back in the four scenes with a moving camera.
- **`Steady` hurt for the same reason.** In a walk nearly everything moves by fractions of a pixel. Each read of the history between its pixels blurs it, and both rules hold on to it all the same.

So both now look at how far between its pixels the history was read. On whole pixels nothing changes. In the middle of four pixels, `Outlines` asks for a trust of 0.35 instead of 0.7, and `Steady` keeps a quarter of its strength.

| Variant tried | Result |
|---|---|
| `Outlines` without its trust limit | +0.22 to +0.49 dB in the walks, but dark wires with their own motion change 15 % more |
| The limit only where the samples miss the line | the same |
| The limit only on lines | +0.16 to +0.56 dB, but just-uncovered areas lose 0.25 dB and the wires change 4 % more |
| The limit only on thin things, told by the depth | +0.05 to +0.19 dB, and more time in the depth pass |
| The same, told by the sign of the depth step | up to 3 dB worse in just-uncovered areas |
| `Outlines` without following the nearer motion | 0.08 to 0.13 dB worse in the walks, and the wires change 25 % more |
| **Both rules by the place of the read** | **+0.27 to +0.44 dB in the walks, and the wires as steady as before** |

A stronger dependence in `Steady` gave another 0.01 to 0.04 dB and let cables change a little more, a weaker one the opposite. The middle was kept.

**Check on scenes that were not used for this.** Six more 3D scenes were made for it, and run only after the choice. PSNR in dB and, in brackets, specks per million:

| | walk | walk and turn | run | walk and look up | creeping | standing still |
|---|--:|--:|--:|--:|--:|--:|
| `fast`: no rules | 28.84 (419) | 28.66 (375) | 29.24 (382) | 28.79 (310) | 29.56 (336) | 29.71 (276) |
| `medium` 0.0.1 | 28.42 (518) | 28.33 (560) | 28.74 (526) | 28.34 (427) | 29.51 (392) | 29.85 (400) |
| **`medium`** | 28.83 (466) | 28.74 (447) | 29.21 (445) | 28.69 (369) | 29.66 (385) | 29.92 (395) |
| **`quality`** | 28.88 (454) | 28.81 (450) | 29.26 (449) | 28.73 (364) | 29.72 (359) | 29.96 (352) |

- **`medium` went from up to 0.50 dB behind `fast` to at most 0.10 dB behind it**, and `quality` is at most 0.05 dB behind. Thin things still change 3 to 10 % less than with `fast`.
- **There are still more specks than with `fast`**, 7 to 28 % with `quality`, and fewer than before in the walks.
- **The time is the same** within 0.01 ms.
- **What it costs:** two new flat scenes have cables that move on their own by fractions of a pixel. There they change up to 9 % more per frame than with 0.0.1 (still 17 % less than with `fast` when they move fast) and are 6 to 9 % closer to the truth. In both, `fast` stays closer to it at 4K Performance:
  by 10 % for fast cables and by 32 % for slow ones, against 20 and 41 % before.
- In the scenes that move by whole pixels hardly anything changes, so the tables above still hold. The largest difference: 4 to 5 % more specks around dark wires with their own motion in 4K Balanced.

## A real game

**CONTROL Resonant.** Six recordings of the game's own inputs (2258x1270 → 3840x2160) were replayed through both builds:

| Recording | Change on thin things with their own motion | Isolated specks per million |
|---|--:|--:|
| slow pan 1 | −45.1 % | 497 → 232 |
| slow pan 2 | −36.6 % | 265 → 204 |
| slow pan 3 | −40.3 % | 287 → 372 |
| slow pan 4 | −30.1 % | 143 → 175 |
| fast turn 1 | −8.2 % | 147 → 160 |
| fast turn 2 | −34.5 % | 101 → 117 |

**By eye** the author found it similar at first, and later "perhaps a bit smoother". That is why the next round asked for a gain that can be seen.
