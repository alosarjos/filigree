# How it works

What FSR 4 does inside, why the light version flickers and blurs, and what Filigree's nine rules do about it. It comes from reading cyboman's source and from measurements on an RX 7800 XT.
AMD has not published a description of its network, so the parts about it are what the shaders show. "4K" means 1920x1080 → 3840x2160. The experiments behind each rule
are in the [research notes](research/README.md).

**On this page:** [one frame, step by step](#one-frame-step-by-step) · [the three versions](#the-three-versions) · [why thin detail flickers](#why-thin-detail-flickers) · [the motion rules](#the-motion-rules) · [why the picture is soft](#why-the-picture-is-soft) ·
[the detail rules](#the-detail-rules) · [what was left out](#what-was-tried-and-left-out)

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

## The three versions

| | Network grid at 4K | Final pass |
|---|---|---|
| AMD 4.1.2 and cyboman's `exact` | 1920x1080 | AMD's, which never limits the history |
| cyboman's beta 3, the base of 0.1.0 | 1280x720 (output / 3) | cyboman's. The history is limited to the 3x3 new samples around the pixel, ± 0.08, wherever something moves more than a quarter of a pixel |
| cyboman's beta 4 and Filigree `fast` | 1280x720 | as beta 3, but a bright line in the history that is 5 pixels long or longer is not limited |
| Filigree `medium` | 1280x720 | as beta 3, plus the five motion rules |
| Filigree `quality` | 1280x720 | as beta 3, plus the motion rules and the four detail rules |

All three are the same DLL. The `Preset` key picks the rules that are on, and each rule has a key of its own that wins over it. The network is AMD's in every version, with the same weights.

The coarser grid is where cyboman's beta gets its speed. Limiting the history is the usual way to stop trails. It is also what hurts thin detail.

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
| `Steady` | The picture takes the new samples one frame later than the history does, so what the next frame would take back is mostly not shown. It also gives back the detail lost by reading the history between its pixels. Flat areas are left out, so that they follow the light at once. The further between its pixels the history was read, the less of this: a quarter is left in the middle of four pixels |
| `Outlines` | If a nearer thing with its own motion lies beside the pixel, and last frame's depth shows it where that motion comes from, the pixel follows the thing's motion. The history is then trusted by at least 0.7, if the light agrees, and by at least 0.35 where it was read in the middle of four pixels |

`Steady` and `Outlines` hold on to the history, and that is only right while the history is good. When the camera walks, everything moves by fractions of a pixel, each read blurs the history a little more, and holding on to it costs accuracy. That is why both give way there:
[how this was found](research/2-motion.md#the-fix-for-3d-walks).

With sharpening on, the sharpening pass used to read the history, which undid any rule that shows something other than what it stores. It now reads a picture of its own.

The effect of single rules at 4K, in frame-to-frame change against the same build without rules. In these scenes everything moves by whole pixels:

| Rule | Wires with the background | Dark wires on the sky | Dark wires with their own motion | Other effects |
|---|--:|--:|--:|---|
| `ThinHistory` | −72 % | −31 % | −1 % | background +0.34 dB |
| `Uncovered` | 0 | 0 | 0 | uncovered areas +0.84 dB, ghost outline −25 % |
| All five, final version | −83 % | −53 % | −29 % | see [BENCHMARKS.md](BENCHMARKS.md) |

The rules use shaders of their own. With `Preset=fast`, beta 4's shaders run, and the picture is bit for bit the same.

## Why the picture is soft

`medium` shows about half of the finest detail of a native picture. Three things take it away:

**Reading the history between its pixels.** When something moves by a fraction of a pixel, the old picture has to be read between its pixels, which blurs it a little. A new sample stays in the history for about ten frames, so it is blurred about ten times. Beta 3 and AMD use a filter with four samples
per axis for this. It was the largest loss found. Movement by whole pixels doesn't show it at all.

**New samples come in too slowly to repair it.** At most 10 % of the nearest new sample goes into the history, however blurred that history already is.

**Trust in the history is a bit too low.** The network decides it on a coarse grid. Where it hesitates, the picture takes more of the new samples, which are few and soft.

Sharpening can't fix any of this. It makes the detail that is there stronger, right or wrong. Making `medium` sharper by any factor brings it less than 1 % closer to the reference.

## The detail rules

| Rule | How |
|---|---|
| `FineHistory` | Reads the history with six samples per axis (a Lagrange filter) instead of four. This keeps isolated dots alive too, so a dot that stands out from all four sides wears away on purpose |
| `Renew` | Where the history was read between its pixels, the nearest new sample counts up to three times as much. Only if it is close to the history, and not on lines, because there the extra share turns into flicker |
| `Trust` | Raises the trust in the history a little where last frame's depth confirms the surface, the samples don't contradict it and there is contrast. Not on lines, and not on flat areas, which have to follow the light at once |
| `LoneDots` | A rewrite of FSR's sharpening pass with one step before it: a pixel may stand out from its four neighbours by 0.1 at most in each colour channel. It works only in games that use FSR's sharpening |

What each rule does on its own, added to `medium` (AMD's sample and scenes with a known true picture, sharpening on):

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

- `FineHistory` brings most of the gain in slow pans and on thin lines.
- `Renew` brings as much sharpness in the sample, and more specks.
- `Trust` sharpens nothing. It makes the picture a little steadier.
- `LoneDots` does almost nothing by itself. It is for the other three: without it, `quality` had 13.7 specks per million in the sample instead of 12.6.

## What was tried and left out

| Idea | Why not |
|---|---|
| Not limiting the history anywhere | Just-uncovered areas got 0.3 dB worse, with no gain on wires |
| Ignoring very small changes | The picture at rest gets calmer, but mid grays lag 6 to 47 % longer behind a fade |
| More trust in the history on all thin detail | Smears: fine stripes get up to 31 % worse |
| 0.92 instead of 0.7 trust in `Outlines` | Cables 57 % steadier, but with over a thousand stray specks per million pixels |
| `Outlines` with full trust also between the pixels | Up to 0.5 dB further from the truth when the camera walks |
| `Outlines` without its trust limit | The best in 3D walks, but dark wires with their own motion change 15 % more per frame |
| `Outlines` in very fast turns | Rough edges, so it switches itself off above 1/60 of the picture per frame |
| Full tests in the final pass, without the stored depth | 0.27 ms instead of 0.10 |
| A network grid between output / 2.7 and output / 2.9 | More detail, but not closer to the reference |
| New samples count more everywhere | Wires flicker 20 to 56 % more |
| A sharper cubic filter for the history | Errors build up from frame to frame |
| `LoneDots` as a pass of its own, for games without sharpening | 8 % more upscaler time |
| Training the network's last layers for this grid | +0.09 dB, below the 0.10 dB set as the minimum. The weights stay AMD's |

The full lists, with numbers: [motion](research/2-motion.md), [detail](research/3-detail.md), [speed](research/1-speed.md).

## What this can't fix

- The jitter pattern, the texture detail and the quality of the motion vectors are up to the game.
- Telling a wire from noise better than the network does would need a network trained for it.
- In 3D scenes AMD's picture, with its finer grid, is still 0.1 to 1.4 dB closer to the truth.
- Cables that drift slowly against their background, by fractions of a pixel, end up further from the truth with the rules than without: see [what the rules cost](BENCHMARKS.md#what-the-rules-cost).
- DLSS's transformer models look at the whole frame and at several frames. That doesn't fit in this design or its time budget.

## Sources

- cyboman's [source and notes](https://github.com/zgauthier2000/fsr4-shader-performance-overrides/tree/a05b1a2ae002dcda5568778c22ccd59d0867a094/research/lossy-beta) and reference scenes.
- AMD's [FSR 2](https://github.com/GPUOpen-Effects/FidelityFX-FSR2) and [FSR 3.1](https://github.com/GPUOpen-LibrariesAndSDKs/FidelityFX-SDK/blob/v1.1.4/docs/techniques/super-resolution-upscaler.md) documentation: locks that keep thin lines from being limited. `LineLock` and `ThinHistory` follow that idea.
- Brian Karis, [High Quality Temporal Supersampling](https://de45xmedrsdbp.cloudfront.net/Resources/files/TemporalAA_small-59732822.pdf) (2014): taking less of the new frame when the history is close to its limit. A starting point for `Steady`.
- NVIDIA's [DLSS programming guide](https://github.com/NVIDIA/DLSS/blob/main/doc/DLSS_Programming_Guide_Release.pdf): what thin lines need from a game's motion vectors.
