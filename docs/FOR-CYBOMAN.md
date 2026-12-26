# For cyboman: what Filigree does with your beta

This page is for the author of [fsr4-shader-performance-overrides](https://github.com/zgauthier2000/fsr4-shader-performance-overrides). It says what was changed in your source, why, what came of it, and which parts could be of use to you. It assumes you know your code.
Everybody else will be better off with [How it works](HOW-IT-WORKS.md).

**In short**

- **Base:** `research/lossy-beta/` at your commit `a05b1a2`, beta 4, without `vulkan/`. The [first commit](https://github.com/alosarjos/filigree/commit/fba6036) here is that folder at `7f6b851`, beta 3, unmodified. The results on this page are measured against beta 4.
- **Size:** 232 lines added and 28 removed in 7 files. Most of it is in `final.hlsl` and one new 17-line pass.
- **Two changes keep your picture bit for bit:** a fix for games that chain version descriptors, and the model passes of your `exact` build. Together: 1.98 → 1.92 ms in AMD's sample at 4K Performance.
- **Your thin-line exception is in `fast`, but not with the rules:** `ThinHistory` already keeps those lines, and adding `thinLine()` to it moved 1 of 484 values by more than 5 %.
- **Nine rules in the final pass change it:** thin detail flickers less in motion, and fine texture is sharper. All nine take 0.18 ms at 4K.
- **The network, its weights and its grid are yours and AMD's**, untouched.

**On this page:** [your request](#your-request-not-to-build-on-the-beta) · [the changes](#the-changes-one-by-one) · [how the rules fit in](#how-the-rules-fit-into-your-code) · [the rules](#the-nine-rules) · [results](#results) · [what could be useful to you](#what-could-be-useful-to-you) ·
[what failed](#what-was-tried-and-failed) · [things noticed](#things-noticed-in-the-source-tree) · [not tested](#not-tested)

## Your request not to build on the beta

Your source and release notes ask developers not to base other projects on the beta while it can still change. Filigree does it anyway, so it is set up to keep the consequences here:

- It is pinned to `a05b1a2` and does not follow your branch by itself. Nothing you change or remove can break it, and you need to keep nothing stable for it.
- The README, the release notes and `NOTICE.md` call it an unofficial, modified build and send bug reports to [this repository](https://github.com/alosarjos/filigree/issues), not to you.
- It has its own name. The version string is still your `4.1.2-beta4-cyboman`, and the log tells the two apart with the line `Filigree: preset …`.

If you want the name, the version string or the way your work is credited changed, please [open an issue](https://github.com/alosarjos/filigree/issues).

The changes are GPL-2.0-or-later, like your code. Take whatever is useful.

## The changes, one by one

| Commit | Change | Lines | Picture |
|---|---|--:|---|
| [`8f4efcb`](https://github.com/alosarjos/filigree/commit/8f4efcb) | Keeps your own passes when the game chains version descriptors | +6 −5 | the same |
| [`4690b4a`](https://github.com/alosarjos/filigree/commit/4690b4a) | Uses `exact`'s rewritten model passes | +20 | the same |
| [`e67fd78`](https://github.com/alosarjos/filigree/commit/e67fd78) | `CXXEXTRA` in `build.sh`, for diagnostic builds | +1 −1 | the same |
| [`ea9e6c6`](https://github.com/alosarjos/filigree/commit/ea9e6c6) | The five motion rules and their depth pass | +136 −21 | changed |
| [`3877299`](https://github.com/alosarjos/filigree/commit/3877299), [`22e74d7`](https://github.com/alosarjos/filigree/commit/22e74d7), [`e4a8952`](https://github.com/alosarjos/filigree/commit/e4a8952) | The four detail rules and two corrections to them | +77 −14 | changed |
| [`3be285e`](https://github.com/alosarjos/filigree/commit/3be285e) | `Preset=fast`, `medium` or `quality` | +8 −6 | |
| [`66873a0`](https://github.com/alosarjos/filigree/commit/66873a0) | `Steady` and `Outlines` give way in 3D walks | +5 −5 | changed |

The first two are independent of everything else and apply to `7f6b851` as they are:

```bash
git fetch https://github.com/alosarjos/filigree main
git cherry-pick 8f4efcb                                  # version descriptors
git cherry-pick 4690b4a                                  # model passes
git diff fba6036 FETCH_HEAD -- research/lossy-beta       # the whole diff
```

## How the rules fit into your code

- **Your shaders are still there.** The rules are `MOTION` and `FINE` blocks in `final.hlsl`, compiled into variants of their own: `Fm_*` with the motion rules, `Fd_*` with both groups. With every rule off, your `F_d5` and `F_ptd` run and the frame hashes equal those of your release, at 4K and 1440p.
- **One new pass**, `motion_depth.hlsl`. For each render pixel it stores the nearest and the farthest depth of the 3x3 around it, its own depth, and which of the nine is the nearest. Two RGBA16F textures at render size hold this frame's and the last one's: 33 MB at 1080p.
  With them the final pass can check what the history shows at a place instead of guessing it from colors.
- **The history's fourth channel** counts on how many frames a line was seen. Your skipped-frame pass uses that channel for its firefly cap, so the rules switch themselves off when `Skip` is on.
- **The history read** takes five samples in the rule variants, not nine: the corners are left out and the weights rescaled. `FineHistory` adds four more on the axes.
- **Sharpening no longer reads the history** while the rules run. `Steady` shows something other than what it stores, and RCAS on `hist` undid that. The final pass writes the picture to show into a texture of its own (33 MB at 4K with `FastHistory`), and only when sharpening is on.
- **Constants** follow `c8` in the same buffer. Slots `t10`, `t11` and `u10` are taken, so the rules don't mix with your `UMF` and `DIAG16` builds.
- **The rules are off** with frame skipping, when both axes are scaled by more than 2, and if their textures can't be created. `LoneDots` is separate: it needs sharpening and doesn't run on non-linear color.
- **OptiScaler's tab doesn't show them.** They are read once from the ini.

## The nine rules

| Rule | What your beta does | What the rule does |
|---|---|---|
| `ThinHistory` | Clamps the history to the 3x3 new samples ± 0.08 wherever something moves more than a quarter of a pixel. A wire that the samples miss is cut out, except, since beta 4, a bright one at least 5 pixels long | Clamps only beside different motion and on broken values. It is close to what you did in the lossy build (`65dd72d`, `a543776`, `4cf6f07`), but told by last frame's depth |
| `Uncovered` | Leaves just-uncovered areas to the clamp and the network's trust | No trust where last frame's depth shows that something nearer stood there |
| `LineLock` | | A line seen on two frames is kept while the samples miss it |
| `Steady` | Shows the new history at once | Shows the new samples one frame later than it stores them, except in flat areas |
| `Outlines` | Uses the motion of the nearest depth of the pixels around | Follows a thin nearer thing with its own motion if last frame's depth confirms it, and keeps at least 0.35 to 0.7 trust there |
| `FineHistory` | Reads the history with a cubic filter, four samples per axis | Six samples per axis (Lagrange). Lone dots wear away on purpose |
| `Renew` | Gives the nearest new sample at most 10 % | Up to three times that where the history was read between its pixels, close to it, and not on lines |
| `Trust` | Takes `al` as the heads give it | Raises it a little where depth confirms the surface and the samples agree. Not on lines or flat areas |
| `LoneDots` | Runs AMD's RCAS | Before RCAS, a pixel may stand out from its four neighbours by 0.1 at most in each channel |

What led to them, from replacing one stage of your final pass at a time by its best possible value:

- **Wires that move with their background** are lost to the clamp. Without it, light wires go from 16.3 to 19.0 dB.
- **Wires with their own motion** get the background's vector on frames where no sample hits them. AMD's build has the same problem.
- **Softness** comes mostly from the history being read between its pixels frame after frame. Scenes that move by whole pixels don't show it at all.

## Results

RX 7800 XT, Mesa 26.3.3, Proton. AMD's sample at 1080p → 4K, sharpening on, against NativeAA:

| | Your beta 4 | `fast` | `medium`: + motion rules | `quality`: + detail rules |
|---|--:|--:|--:|--:|
| Upscaler | 1.98 ms | 1.92 ms | 2.00 ms | 2.08 ms |
| PSNR | 35.62 dB | 35.62 dB | 35.74 dB | 36.03 dB |
| Detail (1 = native) | 0.608 | 0.608 | 0.609 | 0.714 |
| Error of the finest detail (0 = none) | 0.707 | 0.707 | 0.695 | 0.663 |
| Specks per million | 13.1 | 13.7 | 13.1 | 12.8 |

The first two are the same picture: the specks show how far two captures of it can differ. Synthetic scenes at 1080p → 4K, sharpening off. *Change* is how much a detail changes per frame along its motion, in levels of 255:

| | Beta 3 | Beta 4 = `fast` | `medium` | `quality` | Your `exact` |
|---|--:|--:|--:|--:|--:|
| Thin wires, slow pan: brightness (true: 199.6) | 140.2 | 180.4 | 182.5 | 182.3 | 189.6 |
| Thin wires, slow pan: change | 16.10 | 4.94 | 2.81 | 2.80 | 2.94 |
| Thin wires, fast pan: change | 16.11 | 6.34 | 5.06 | 5.04 | 3.92 |
| Dark wires with their own motion: change | 32.44 | 32.44 | 23.03 | 22.95 | 34.56 |
| Thin lines, pan by fractions of a pixel: change | 26.33 | 23.35 | 14.29 | 11.48 | 16.96 |
| Areas just uncovered: PSNR | 31.82 dB | 31.71 dB | 32.59 dB | 32.55 dB | 33.16 dB |
| Slow pan by fractions of a pixel: PSNR | 29.29 dB | 29.30 dB | 29.43 dB | 30.24 dB | 30.10 dB |

**What got worse against your picture:**

- 41 of 318 measured values are more than 5 % worse with `quality`, 149 are better and 128 the same. Most of the worse ones are specks.
- After a sudden drop of light there are 373 specks per million instead of 119.
- Cables that drift slowly against their background are further from the truth: an error of 9.03 instead of 6.90.
- In 3D scenes the gain is close to nothing: −0.10 to +0.15 dB in six scenes that were not used to choose the rules. `exact` is still 0.1 to 1.4 dB closer to the truth than `quality` in all the 3D scenes.

Every number and how it was measured: [benchmarks](BENCHMARKS.md), [test method](research/test-method.md). The metrics for wires, ghosts, foliage, particles, rain and fades follow yours.

## What could be useful to you

In the order in which it seems worth your time:

1. **The version descriptors** (`8f4efcb`). Cyberpunk 2077 chains `0x2000e` when it creates the upscaler, and SDK 2.x games may chain `0x1000b`. Your beta takes either for an unknown description and gives the whole context to the `exact` DLL, so the game never runs the beta. The fix copies these links and
   passes them on if the `exact` context is needed later. Unknown types still fall back. In Cyberpunk the log now shows `own passes`.
2. **`exact`'s model passes** (`4690b4a`). Eight of the twelve have a rewrite in `windows/prebuilt/fsr4-overrides`. A build step swaps them in by container hash. It saves 63 µs per frame at 4K, 50 of them in pass 11, and the frames are identical.
3. **Six samples for the history** (`FineHistory`). The largest single gain in the picture: alone on top of `medium`, +0.16 dB in the sample, +0.74 dB in a slow pan by fractions of a pixel and +1.86 dB with thin lines. It doesn't need the depth pass. It does keep stray dots alive, so it needs something that wears them away.
4. **Last frame's depth in a small texture.** The motion rules without it took 0.27 ms, with it 0.10 ms, and left fewer stray specks.
5. **Sharpening that reads the history.** Harmless in your beta, where the two are the same picture. It matters as soon as a rule shows something other than what it stores.

## What was tried and failed

- **Finer grids** between output / 2.7 and output / 2.9: more detail, but not closer to the reference.
- **No clamp anywhere:** just-uncovered areas lose 0.3 dB, and wires gain nothing over `ThinHistory`.
- **More trust on all thin detail:** smears, as you found in `eafddad`.
- **Ignoring very small changes,** as in your lossy build: calmer at rest, but mid grays lag 6 to 47 % longer behind a fade.
- **Fewer barriers, no clears:** the picture breaks. Your barriers are all needed.
- **32-wide waves and other group shapes** in the final pass: 3 to 40 µs slower. 8x8 is best.
- **Training the last layers for the coarser grid:** +0.09 dB on unseen pictures. The limit set before starting was 0.10 dB, so the weights are not used.

With numbers: [speed](research/1-speed.md), [motion](research/2-motion.md), [detail](research/3-detail.md).

## Things noticed in the source tree

- **`prepass/` was missing in beta 3,** so a fresh clone didn't build. Beta 4 has the four files; they are the same as the ones in your released DLLs.
- **The shaders can be reproduced, the DLL can't quite.** With DXC 1.9.2609 all 102 embedded files equal those of your release. The C++ part came out different with the four versions of llvm-mingw tried (20261020, 20261104, 20261117 and 20261202), though the picture is the same. The version you use would be good to have in the README.

## Not tested

- **By eye:** `quality` has not been judged in games yet. `medium` in its first form looked similar to beta 3 in play, "perhaps a bit smoother".
- The rules with the Lite model, and in dynamic resolution. The code allows both.
- Any other card, Windows, and OptiScaler.
