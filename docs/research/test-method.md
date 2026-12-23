# Test method

How the numbers in this repository are made, and how far to trust them. One computer: Radeon RX 7800 XT, Ryzen 7 7800X3D, Arch Linux, Mesa (RADV), Proton Wineland.

## Three ways to run the upscaler

| | What it is | Used for |
|---|---|---|
| **Sample** | AMD's FSR sample from the FidelityFX SDK, 1080p → 4K, a camera that moves the same way in every run, sharpening at 0.8 | time and frame rate as in a game, picture against native 4K |
| **Harness** | A small DirectX 12 program that feeds the DLL the same made-up frames every time and reads the GPU's clock around `ffxDispatch` | precise times, and frame hashes to prove that two builds give the same picture |
| **Scene rig** | The same idea with synthetic scenes whose true picture is known | flicker, ghosting, fades, fine detail |

The DLL is swapped in the way a game would get it. A run only counts if the DLL's log says that its own passes did the work.

**Times** are the median of three rounds. In each round the builds run one after the other, so a slow drift of the card's clock hits all of them. No game runs meanwhile.

## Scenes

Every scene is 40 frames long and only the last 8 are scored, once the history has settled. The textures come from a frame of AMD's sample. Twenty scenes run at two sizes, 1080p → 4K (Performance, `perf/`) and 2258x1270 → 4K (Balanced, `bal/`):

| Scene | What it shows |
|---|---|
| `wires_slow`, `wires_fast` | Bright wires, 1.5 pixels wide, that move with the background |
| `wires_sky`, `wires_par` | Dark wires on a bright sky, moving with it or on their own (parallax) |
| `moving` | An object with fine stripes and a railing crosses a moving background: ghosts, uncovered areas |
| `railpan` | A railing in a pan |
| `foliage` | 12,500 leaves in a pan |
| `particles`, `partpan` | 400 small lights, camera still or moving |
| `rain` | Streaks that fall 12 pixels a frame |
| `rest` | Nothing moves: what still changes is noise |
| `fade`, `fadepan`, `flashpan` | The light changes slowly, or drops at once |
| `subslow`, `subfast`, `subwires` | Pans by fractions of a pixel, the last one with thin lines. They show the detail that is lost when the history is read between its pixels |
| `subpar`, `subdrift` | The same with cables nearer than the picture that move on their own, also by fractions of a pixel: fast, or slowly |
| `walk3d`, `turn3d`, `side3d` | A ray-traced 3D scene with walls, columns, wire mesh, cables, leaves and a moving crate. The camera walks, turns, or walks sideways |

Eight more 3D scenes (`val/`, Performance size) use other layouts and movements: slow and fast walks, walking backwards, a very fast turn, a tilt, standing still. They were made to check the finished rules on scenes that had not been used to choose them. Five of them later served to find [the fix for 3D walks](2-motion.md#the-fix-for-3d-walks), so six more were made (`val2/`, *held out* in the tables): a walk, a walk with a turn, a run, a walk with a look
up, creeping, and standing still. They were run only once the fix was chosen.

In the 3D scenes a render pixel is one sample at its jittered centre, as in a game, and the true picture has 25 samples per output pixel. Motion vectors and depth are exact.

## Metrics

| Name | What it is | Better |
|---|---|:-:|
| **PSNR** | Closeness to the reference, in dB | higher |
| **tPSNR** | The same for the difference between each frame and the one before. Reacts to flicker and trails | higher |
| **Detail** | Mean strength of fine edges (the Laplacian of brightness) relative to the reference. Also rises with noise and oversharpening | near 1 |
| **Detail error** | The finest detail is the brightness minus its 5x5 blur. This is the size of its error relative to the detail itself. 0 = perfect, 1 = as bad as no fine detail | lower |
| **Detail shown** | How much of the reference's fine detail is present, in the right place | near 1 |
| **Specks** | Pixels per million that stand out from all 8 neighbours by more than 10 levels of 255, where the reference has no such pixel. In the sample they must also be new since the last frame | lower |
| **Change** | Mean change of a detail from one frame to the next along its motion, in levels of 255 | lower |

Some scenes have special ones: brightness of the wires, error where a ghost would be, PSNR of just-uncovered areas, frames of lag behind a fade.

**Reference.** For the synthetic scenes it is the true picture. For the sample it is the same frame in native 4K, over a stretch of the camera move. Captures that lag the camera by a frame are detected and lined up first.

## When a change passes

- With its keys off, the picture is bit-identical to the version before.
- The upscaler time stays within the budget set before starting, in the harness at both sizes and in the sample.
- In the sample, detail and its error are better, and PSNR and tPSNR are not lower.
- In the synthetic scenes, no change, ghost, lag, foliage, rain or speck value is more than 5 % worse, and no PSNR more than 0.05 dB lower.

A miss is reported as a miss, also when it is by a hair.

## How far to trust it

- **One card, one driver, one system.** Other cards will give other times.
- **The sample's reference favours AMD.** Native 4K was rendered with AMD's model as anti-aliasing, so it has AMD's look. The synthetic scenes don't have this problem, and count for more where the two disagree.
- **One real scene.** The sample shows Intel's Sponza, a stone courtyard. The synthetic scenes use its textures, so they are not a different kind of material.
- **Eyes are not a metric.** A gain counts here if it is measurable. Whether it can be seen is said separately.
- **Repeatability.** Two captures of the same picture differ by 0.02 dB at most, harness times by about 0.01 ms.
- **Not measured:** sRGB and PQ input (it goes to the `exact` DLL), outputs above 4K, dynamic resolution, long sessions, Windows, other cards. CONTROL Resonant is the only game that was measured, and only for the motion rules.

The programs and scene generators are not part of this repository yet.

## Credits

The metrics for wires, ghosts, foliage, particles, rain and fades follow [cyboman's](https://github.com/zgauthier2000/fsr4-shader-performance-overrides). The sample's scene is Intel Sponza by Frank Meinl and others, 2022, from the
[Intel Sample Library](https://www.intel.com/content/www/us/en/developer/topic-technology/graphics-processing-research/samples.html).
