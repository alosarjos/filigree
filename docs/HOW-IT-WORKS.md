# How it works

What FSR 4 does inside, why the light version flickers on thin detail, and what the five motion rules do about it. It comes from reading cyboman's source and from measurements on an RX 7800 XT.
AMD has not published a description of its network, so the parts about it are what the shaders show. "4K" means 1920x1080 → 3840x2160.

## One frame, step by step

1. **Inputs.** The game gives the picture at render size (shifted a little every frame, the *jitter*), depth, motion vectors and exposure. From the previous frame there is the **history**, which is the upscaled
   picture, and a small image that is the network's own memory.
2. **Prepass.** It moves the history to where things are now, using the motion vectors, and packs old and new picture into the network's input.
3. **The network.** 12 passes in 8-bit integers, shaped like a U-Net: it goes down to a coarse grid and back up.
4. **The heads.** Small final layers that turn the network's result into four values for the picture:

   | Output | Meaning |
   |---|---|
   | `al` | Trust in the history: 1 keeps the old picture, 0 takes the new samples |
   | `A`, `B` | How sharp the filter for the new samples is, across x and y |
   | `rho` | The filter's angle, so that it can follow slanted edges |

   Four more values go to the network's memory for the next frame.
5. **The final pass.** For every output pixel: filter the new samples with that shape, mix a little of the nearest sample into the history (10 % at most), and blend the two with `al`. The result is the picture and also the
   next frame's history.
6. **Sharpening**, if the game asks for it.

**The network never outputs a color.** It only says how far to trust the old picture and which filter to use. So the final pass can be changed without retraining anything.

## Where the builds differ

| | Network grid at 4K | Final pass |
|---|---|---|
| AMD 4.1.2 and cyboman's `exact` | 1920x1080 | AMD's, which never limits the history |
| cyboman's beta 3 | 1280x720 (output / 3) | cyboman's. The history is limited to the 3x3 new samples around the pixel, ± 0.08, wherever something moves more than a quarter of a pixel |
| fsr4-override | as beta 3 | as beta 3, plus the motion rules |

The coarser grid is where beta 3 gets its speed. Limiting the history is the usual way to stop trails. It is also what hurts thin detail.

## Why thin detail flickers

A simulator that repeats the final pass from recorded data let one stage at a time be replaced by its best possible value. It showed two separate problems:

**Wires that move with the background are cut by the limit.** A wire thinner than a sample is missed by the samples on some frames. None of the nine samples around the pixel contains it, so the limit
removes it from the history. A few frames later a sample hits it and it comes back. Without the limit, light wires go from 16.3 to 19.0 dB (PSNR, 1080p output). AMD's pass has no such limit, which is why it is steady there.

**Wires that move against their background get the wrong motion.** On a frame where no sample hits the wire, the pixel gets the background's motion vector. The history is then read from the wrong place, and the
network sees a change that is not there. AMD's build has this problem too (34.6 levels of change per frame, against 32.4 for beta 3). Cables hanging in front of a far wall or the sky are this case.

Areas that a moving object has just uncovered are a third case. There the history shows the object, and the coarse grid can't tell exactly where the uncovered band begins.

## The motion rules

All five use one new thing: a small pass (`shaders/motion_depth.hlsl`) that stores the **nearest and farthest depth around each render pixel** and keeps it for one frame. Last frame's depth tells the final pass what the
history shows at a place, instead of having to guess it from colors.

| Rule | How |
|---|---|
| `ThinHistory` | Limits the history only next to something with a different motion and on broken values, not everywhere something moves |
| `Uncovered` | If last frame's depth says that something nearer stood at the place the history comes from, that history is not trusted |
| `LineLock` | Counts for how many frames a line has been seen, in the history's spare fourth channel. After two it is kept while the samples miss it |
| `Steady` | The picture takes the new samples one frame later than the history does, so what the next frame would take back is mostly not shown. It also gives back the detail lost by reading the history between its pixels. Flat areas are left out, so that they follow the light at once |
| `Outlines` | If a nearer thing with its own motion lies beside the pixel, and last frame's depth shows it where that motion comes from, the pixel follows the thing's motion. The history is then trusted by at least 0.7, if the light agrees |

With sharpening on, the sharpening pass used to read the history, which undid any rule that shows something other than what it stores. It now reads a picture of its own.

The effect of single rules at 4K, in frame-to-frame change against the same build without rules:

| Rule | Wires with the background | Dark wires on the sky | Dark wires with their own motion | Other effects |
|---|--:|--:|--:|---|
| `ThinHistory` | −72 % | −31 % | −1 % | background +0.34 dB |
| `Uncovered` | 0 | 0 | 0 | uncovered areas +0.84 dB, ghost outline −25 % |
| All five, final version | −83 % | −53 % | −29 % | see [BENCHMARKS.md](BENCHMARKS.md) |

The rules use shaders of their own. With all five at 0, beta 3's shaders run, and the picture is bit for bit the same.

## What was tried and left out

| Idea | Why not |
|---|---|
| Not limiting the history anywhere | Just-uncovered areas got 0.3 dB worse, with no gain on wires |
| Ignoring very small changes | The picture at rest gets calmer, but mid grays lag 6 to 47 % longer behind a fade |
| More trust in the history on all thin detail | Smears: fine stripes get up to 31 % worse |
| 0.92 instead of 0.7 trust in `Outlines` | Cables 57 % steadier, but with over a thousand stray specks per million pixels |
| `Outlines` in very fast turns | Rough edges, so it switches itself off above 1/60 of the picture per frame |
| Full tests in the final pass, without the stored depth | 0.27 ms instead of 0.10 |

## What this can't fix

- The jitter pattern, the texture detail and the quality of the motion vectors are up to the game.
- Telling a wire from noise better than the network does would need a network trained for it.
- DLSS's transformer models look at the whole frame and at several frames. That doesn't fit in this design or its time budget.

## Sources

- cyboman's [source and notes](https://github.com/zgauthier2000/fsr4-shader-performance-overrides/tree/7f6b85189d37c462a7db14bc7c1f3f3f36d1987b/research/lossy-beta) and reference scenes.
- AMD's [FSR 2](https://github.com/GPUOpen-Effects/FidelityFX-FSR2) and [FSR 3.1](https://github.com/GPUOpen-LibrariesAndSDKs/FidelityFX-SDK/blob/v1.1.4/docs/techniques/super-resolution-upscaler.md) documentation: locks that keep thin lines from being limited. `LineLock` and `ThinHistory` follow that idea.
- Brian Karis, [High Quality Temporal Supersampling](https://de45xmedrsdbp.cloudfront.net/Resources/files/TemporalAA_small-59732822.pdf) (2014): taking less of the new frame when the history is close to its limit. A starting point for `Steady`.
- NVIDIA's [DLSS programming guide](https://github.com/NVIDIA/DLSS/blob/main/doc/DLSS_Programming_Guide_Release.pdf): what thin lines need from a game's motion vectors.
