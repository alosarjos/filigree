<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/img/banner-dark.svg">
    <img alt="Filigree: FSR 4 at half the cost on an RX 7800 XT, with rules that keep thin detail in the picture" src="docs/img/banner-light.svg" width="100%">
  </picture>
</p>

<p align="center">
  <a href="https://github.com/alosarjos/filigree/releases"><img alt="Release" src="https://img.shields.io/github/v/release/alosarjos/filigree?include_prereleases&label=release&color=0d9488"></a>
  <a href="https://github.com/alosarjos/filigree/actions/workflows/build.yml"><img alt="Build" src="https://github.com/alosarjos/filigree/actions/workflows/build.yml/badge.svg?branch=main"></a>
  <a href="LICENSE"><img alt="License: GPL-2.0-or-later" src="https://img.shields.io/badge/license-GPL--2.0--or--later-6366f1"></a>
  <img alt="Tested on RX 7800 XT, Linux" src="https://img.shields.io/badge/tested%20on-RX%207800%20XT%20%C2%B7%20Linux-59636e">
</p>

<p align="center">
  <a href="#three-versions">Versions</a> · <a href="#see-the-difference">Pictures</a> · <a href="#download">Download</a> · <a href="#how-it-compares">Numbers</a> · <a href="#the-nine-rules">Rules</a> · <a href="docs/README.md">Documentation</a>
</p>

**Filigree is a replacement upscaler DLL for DirectX 12 games with FSR 4.** It runs AMD's FSR 4.1.2 network on a coarser grid, so it takes about half the time of AMD's own DLL on a Radeon RX 7800 XT. Nine **rules** in its last pass then win back
much of what the coarser grid loses: wires and railings that flicker, and fine texture that blurs when the camera moves.

It is for people with an RDNA 3 card who play **single-player** games and want more frames without giving up thin detail.

> [!IMPORTANT]
> This is an **unofficial, modified build of [cyboman's FSR 4 beta 4](https://github.com/zgauthier2000/fsr4-shader-performance-overrides)**. The upscaler is cyboman's work; this project adds the rules, one compatibility fix and a small
> speed-up. cyboman asks that no other project be based on the beta while it is still changing, so please don't take problems with this build there: [report them here](https://github.com/alosarjos/filigree/issues).

## Three versions

One DLL holds all three. Pick one with `Preset` in `cyboman-fsr4.ini`:

| `Preset` | What it does | Upscaler | FPS | PSNR | Fine detail |
|---|---|--:|--:|--:|--:|
| `fast` | No rules: the picture of cyboman's beta 4, bit for bit | 1.92 ms | 148.2 | 35.62 dB | 0.608 |
| `medium` | Five **motion rules**: thin detail holds still when things move | 2.00 ms | 146.6 | 35.74 dB | 0.609 |
| **`quality`** (default) | The motion rules and four **detail rules**: sharper as well | **2.08 ms** | **144.6** | **36.03 dB** | **0.714** |
| *AMD FSR 4.1.2, to compare* | *The official DLL* | *4.21 ms* | *110.3* | *35.95 dB* | *0.822* |

RX 7800 XT, AMD's FSR sample, 1080p → 4K, camera moving. PSNR is the closeness to native 4K, fine detail is the sharpness left (1 = native).

**In short:** `quality` takes 51 % less upscaler time than AMD's FSR 4.1.2 and gives 31 % more frames. In this scene it is as close to native 4K as AMD's picture, though not as sharp. In 3D scenes with a known true picture AMD's is still the better one.

## See the difference

**Texture, camera moving.** AMD's FSR sample, 1080p → 4K, enlarged four times without smoothing. Look at the small pits in the stone and the rows in the red cloth.

![The same three places with medium, quality, AMD 4.1.2 and native 4K. The pits in the stone and the rows in the cloth are clearer with quality than with medium](docs/img/crops-sample.png)

**Thin wires in a slow pan.** Eight frames in a row, slowed down. The crop follows the camera, so a perfect upscaler would show a still picture.

![Animation: with fast, the picture of beta 4, small gaps blink in the wires. With medium and quality they stay whole, as with AMD 4.1.2 and in the true picture](docs/img/wires.gif)

**A 3D scene with a known true picture.** The camera walks forward past wire mesh, leaves and stone. In scenes like this one `medium` and `quality` are nearly alike, AMD's stone has a little more texture, and no version draws the whole mesh.

![One frame of the 3D scene, and two enlarged places of it for medium, quality, AMD 4.1.2 and the true picture](docs/img/scene3d.png)

*Pictures: stills from AMD's FSR sample, which shows Intel's [Sponza](https://www.intel.com/content/www/us/en/developer/topic-technology/graphics-processing-research/samples.html) by Frank Meinl and others, 2022, and synthetic scenes made with its textures. In those, AMD's picture comes from cyboman's `exact`, which gives the same one.*

## Before you use it

- **Never in online games or games with anti-cheat.** Modified game files can get your account banned.
- **It is lossy.** The picture is not AMD's. For AMD's exact picture at a better speed, use cyboman's [`exact` build](https://github.com/zgauthier2000/fsr4-shader-performance-overrides).
- **It is a beta of a beta.** It can crash or flicker, and it behaves differently from game to game. If something looks wrong, try `Preset=medium` or `fast`.
- **Tested on one computer:** an RX 7800 XT under Linux with Proton Wineland. Windows, other cards and OptiScaler are untested.

## Download

Get the archive for your setup from the **[releases page](https://github.com/alosarjos/filigree/releases)**:

| Package | For | State |
|---|---|---|
| `…-proton-wineland.tar.xz` | Linux, with Proton Wineland | This is how it was tested |
| `…-optiscaler.7z` | Windows or Linux, with OptiScaler | **Not tested** |

`SHA256SUMS` has the checksums of both. Each archive has an `INSTALL.txt` with the steps below.

<details open>
<summary><b>Install with Proton Wineland (Linux)</b></summary>

<br>

You need [Proton Wineland](https://github.com/nanomatters/proton-salkim) **20261117 or newer**. It swaps the DLLs when the game loads them, so no game file is touched.

1. Extract the archive and keep its files together:
   ```sh
   tar -C ~/.local/share -xf filigree-*-proton-wineland.tar.xz
   ```
2. Put the folder's absolute path in `~/.config/proton/config.ini` (`~` does not work there):
   ```ini
   [global]
   WINE_FFX_PROVIDER = /home/YOU/.local/share/filigree

   ; leave a game out: its Steam app id instead of APPID, and an empty value
   [steam:APPID]
   WINE_FFX_PROVIDER =
   ```
   For a single game, use its launch options instead: `WINE_FFX_PROVIDER=/home/YOU/.local/share/filigree %command%`
3. Start the game and turn on FSR 4 in its settings.

**Another version for one game.** Copy the folder, set `Preset` in the copy's `cyboman-fsr4.ini`, and point that game's section or launch options to the copy.

**Check that it runs.** The last game that loaded it writes `cyboman-fsr4.log` in that folder:

| In the log | Meaning |
|---|---|
| `Filigree: preset quality` | this build is loaded, and not cyboman's own (both report the version `4.1.2-beta4-cyboman`) |
| `frame 1: own passes, …` | it is doing the upscaling |
| `exact DLL runs: …` | the game uses something this build does not handle, such as sRGB or PQ input or an output above 5760x3240, so cyboman's `exact` does the work |
| no new log | Wine kept the game's own files, see below |

**Games it does not cover**

- Games without `amd_fidelityfx_loader_dx12.dll` next to the upscaler. Some Unreal Engine games are like this.
- Games with FSR 3.1 in a single file (`amd_fidelityfx_dx12.dll`), and Vulkan games.
- Games whose FidelityFX files are as new as this set or newer: loader 2.3.0.4555, upscaler 4.1.2, or frame generation above 4.0.2.4555.
- Any game while OptiScaler is active in it.

To uninstall, remove the `WINE_FFX_PROVIDER` line and the folder.

</details>

<details>
<summary><b>Install with OptiScaler (Windows or Linux), not tested</b></summary>

<br>

The DLL is the tested one without its version data, and these are the steps of cyboman's beta 4. You need a current [nightly of OptiScaler](https://github.com/optiscaler/OptiScaler-nightly/releases), a DirectX 12
game, a GPU with shader model 6.6 and the Microsoft Visual C++ runtime (2015-2022, x64; most games install it). Remove cyboman's own beta first, since the file names are the same, and use **one** of these:

| Way | Steps |
|---|---|
| **A. Custom upscaler folder** | Copy all `.dll` files and `cyboman-fsr4.ini` to `custom\cyboman\ffx\` in OptiScaler's folder, then pick **cyboman** in its upscaler list. Nothing is replaced. |
| **B. Replace the FSR 4 file** | Back up OptiScaler's `amd_fidelityfx_upscaler_dx12.dll`, then copy all `.dll` files and the ini next to it. To undo it, put the backup back. |
| **C. ASI plugin** | Copy `cyboman.asi` to OptiScaler's `plugins` folder, and the `_exact` and `_lite` DLLs and the ini to `plugins\cyboman\`. Set `LoadAsiPlugins=true` in `OptiScaler.ini` and pick **cyboman-asi**. |

</details>

## How it compares

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/tradeoff-dark.svg">
  <img alt="Fine detail kept, in percent of native, against FPS: AMD 4.1.2 82 % at 110 FPS, NoExcuse FSR4+ 78 % at 120 FPS, cyboman exact 82 % at 123 FPS, NoExcuse FSR4- 57 % at 137 FPS, quality 71 % at 145 FPS, NoExcuse FSR4- Lite 53 % at 146 FPS, medium 61 % at 147 FPS, cyboman beta 3 61 % at 147 FPS, cyboman beta 4 61 % at 147 FPS, Filigree fast 61 % at 148 FPS" src="docs/img/tradeoff-light.svg" width="860">
</picture>

**The next step up from `quality` is cyboman's `exact`:** AMD's picture, with 15 % fewer frames. The charts below show each side on its own.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/speed-dark.svg">
  <img alt="Upscaler time per frame: Filigree fast 1.92 ms, cyboman beta 3 1.97, cyboman beta 4 1.98, medium 2.00, NoExcuse FSR4- Lite 2.02, quality 2.08, NoExcuse FSR4- 2.47, cyboman exact 3.27, NoExcuse FSR4+ 3.50, AMD 4.1.2 4.21" src="docs/img/speed-light.svg" width="860">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/native-dark.svg">
  <img alt="RMS difference from native 4K in levels of 255: NoExcuse FSR4+ 4.01, quality 4.03, AMD 4.1.2 4.06, cyboman exact 4.06, medium 4.16, cyboman beta 4 4.22, Filigree fast 4.22, cyboman beta 3 4.23, NoExcuse FSR4- 4.45, NoExcuse FSR4- Lite 4.56" src="docs/img/native-light.svg" width="860">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/official-dark.svg">
  <img alt="RMS difference from the picture of AMD FSR 4.1.2 in levels of 255: cyboman exact 1.04, NoExcuse FSR4+ 1.11, quality 2.08, medium 2.27, cyboman beta 4 2.28, cyboman beta 3 2.28, Filigree fast 2.28, NoExcuse FSR4- 2.91, NoExcuse FSR4- Lite 3.17" src="docs/img/official-light.svg" width="860">
</picture>

All ten are about equally far from native here, 4.0 to 4.6 levels. How much they differ from AMD's picture varies more: of the ones that take less than 3 ms, `quality` is the closest to it. About 1 is as close as this scene can show: `exact` gives AMD's own picture. [More about these two](docs/BENCHMARKS.md#closeness-to-native-and-to-amds-picture).

| | FPS | Upscaler | PSNR | tPSNR | Detail | Detail error |
|---|--:|--:|--:|--:|--:|--:|
| AMD FSR 4.1.2, official (INT8) | 110.3 | 4.21 ms | 35.95 dB | 32.95 dB | 0.822 | 0.676 |
| cyboman `exact` | 123.2 | 3.27 ms | 35.96 dB | 32.96 dB | 0.822 | 0.675 |
| cyboman beta 4, Full model | 147.2 | 1.98 ms | 35.62 dB | 32.61 dB | 0.608 | 0.707 |
| cyboman beta 3, Full model | 147.1 | 1.97 ms | 35.60 dB | 32.60 dB | 0.609 | 0.709 |
| NoExcuse-SR `FSR4+` | 119.8 | 3.50 ms | 36.07 dB | 33.08 dB | 0.784 | 0.664 |
| NoExcuse-SR `FSR4-` | 137.0 | 2.47 ms | 35.17 dB | 32.21 dB | 0.570 | 0.732 |
| NoExcuse-SR `FSR4- Lite` | 146.1 | 2.02 ms | 34.95 dB | 32.01 dB | 0.529 | 0.748 |
| Filigree `fast` | 148.2 | 1.92 ms | 35.62 dB | 32.61 dB | 0.608 | 0.707 |
| Filigree `medium` | 146.6 | 2.00 ms | 35.74 dB | 32.73 dB | 0.609 | 0.695 |
| **Filigree `quality`** | **144.6** | **2.08 ms** | **36.03 dB** | **33.04 dB** | **0.714** | **0.663** |

*tPSNR* compares the changes between frames, *detail error* is how far the finest detail is from native's (0 = the same). Beta 4 and the three versions of Filigree were measured on December 26, the others on December 23. The `fast` of 0.1.0 ran on both days and took the same time. Keep in mind:

- The native reference uses AMD's model, which favors AMD, cyboman and this build over NoExcuse-SR.
- One card and one scene.

### In motion

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/motion-dark.svg">
  <img alt="Flicker and ghosting with cyboman beta 4 as 100, for medium, quality and AMD 4.1.2: wires in a slow pan 57, 57 and 59, in a fast pan 80, 80 and 62, thin lines in a sub-pixel pan 61, 49 and 73, fine stripes 73, 68 and 22, railing 41, 40 and 94, ghost outline 64, 64 and 64" src="docs/img/motion-light.svg" width="860">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/detail-dark.svg">
  <img alt="PSNR gain over cyboman beta 4 in dB, for medium, quality and AMD 4.1.2: slow sub-pixel pan +0.13, +0.94 and +0.80, fast sub-pixel pan +0.13, +0.80 and +0.49, standing still in 3D +0.21, +0.31 and +1.64, 3D turn +0.02, +0.12 and +0.69, 3D walk −0.14, −0.07 and +0.39, 3D sprint +0.06, +0.07 and +0.66" src="docs/img/detail-light.svg" width="860">
</picture>

These are synthetic scenes whose true picture is known. AMD's bars were measured with cyboman's `exact`, which gives the same picture. NoExcuse-SR was not measured here.

- **`quality` gains the most when things move by fractions of a pixel**, as in slow pans. There it is ahead of AMD's picture.
- **In 3D scenes AMD's picture is closer to the truth**, by 0.1 to 1.4 dB than `quality`.
- **Against `fast`, `quality` gains up to 0.3 dB there** and loses 0.14 dB at worst. Thin things change less from frame to frame in nearly all of these scenes, but there are more specks. In 0.0.1 the motion rules lost up to 0.5 dB while the camera walked: [how that was fixed](docs/research/2-motion.md#the-fix-for-3d-walks).

**What the rules cost.** With `medium` and `quality`, the picture is slightly too bright right after a sudden drop of light (0.56 and 0.56 levels of 255, 0.32 without rules), and dark wires that move against their background flicker less but end up
a little further from the true picture.

**By eye:** playing, I found `medium` similar to the same build without the rules, perhaps a bit smoother. `quality` has not been judged in games yet.

All the tables, the method and the limits are in **[docs/BENCHMARKS.md](docs/BENCHMARKS.md)**.

## The nine rules

`Preset` turns them on in groups. Each one also has a key of its own in `cyboman-fsr4.ini` that wins over the preset: `1` = on, `0` = off, `auto` = as the preset says. Restart the game after a change.

| | Key | What it does |
|---|---|---|
| **Motion** | `ThinHistory` | A line thinner than a sample stays in the history when the new samples miss it |
| | `Uncovered` | An area that a moving object has just uncovered starts afresh, without the object's trail |
| | `LineLock` | A line seen on two frames or more is kept while the samples miss it |
| | `Steady` | In areas with detail, a change is shown one frame later, which holds back most flashes of a single frame. Also a strength: `0.5` is half |
| | `Outlines` | Thin things that move against their background, such as cables on the sky, keep their own history |
| **Detail** | `FineHistory` | The old picture is read with a finer filter, so moving it by fractions of a pixel blurs it less |
| | `Renew` | Where moving the old picture has blurred it, the new samples count more |
| | `Trust` | The old picture counts a little more where the depth confirms that it shows the same surface |
| | `LoneDots` | Single dots that stand out are held back before FSR's sharpening makes them stronger |

The rules need `Skip=0`, the default. The other settings are cyboman's and are explained in the file.

## How it works

```mermaid
flowchart LR
  A["Game's frame<br/>1080p"] --> B["AMD's network<br/>on a third of the output size"]
  H["Last picture<br/>+ its depth"] --> B
  B -- "how far to trust the last picture,<br/>which filter for the new samples" --> C["Last pass, 4K<br/><b>the rules act here</b>"]
  A --> C
  H --> C
  C --> D["Sharpening<br/><b>LoneDots</b>"] --> E["4K picture"]
  C -. "becomes the last picture" .-> H
```

FSR 4's network never outputs a color. For each spot it says how far to trust the previous picture and which filter to use on the new samples, and a last pass blends the two at full size.

- **cyboman's beta** runs AMD's network on a third of the output size instead of half, with its own last pass. That is where the speed comes from.
- **Flicker comes from that last pass.** It limits the old picture to the colors of the new samples wherever something moves. A wire thinner than a sample is missed on some frames, so it gets cut out of the picture and comes back later. Beta 4 spares bright lines of five pixels or more.
  The motion rules keep last frame's depth, so the pass knows what the old picture shows and when it is safe to keep it.
- **So does much of the blur.** The old picture is read between its pixels about ten times before a new sample fades out of it, and each read blurs a little. The detail rules lose less on each read and put back what is missing.

The long version, with the measurements that led to each rule: **[docs/HOW-IT-WORKS.md](docs/HOW-IT-WORKS.md)**.

## Research

Everything that was measured and tried on the way is in **[docs/research/](docs/research/README.md)**, including what failed:

| | |
|---|---|
| [1. Speed](docs/research/1-speed.md) | Making beta 3 faster with the same picture |
| [2. Motion](docs/research/2-motion.md) | Why thin detail flickers, and the five rules against it |
| [3. Detail](docs/research/3-detail.md) | Sharper and closer to the reference: ten leads, four rules, and training the last layers |
| [Test method](docs/research/test-method.md) | Scenes, metrics, pass criteria and how far to trust them |
| [Related work](docs/research/related-work.md) | What cyboman, NoExcuse-SR, AMD and NVIDIA tried and learned |
| [For cyboman](docs/FOR-CYBOMAN.md) | What was changed in cyboman's beta, commit by commit, and which parts could go back into it |

The data is in [`docs/data/`](docs/data).

## Build it yourself

On Linux with `bash`, `curl`, `git`, `python3`, `tar`, `xz` and `7z`:

```sh
git clone https://github.com/alosarjos/filigree && cd filigree
scripts/fetch.sh            # compilers and AMD's and cyboman's files, pinned by SHA-256
scripts/build.sh            # the DLL, in build/out/ and build/stamped/
scripts/package.sh dev      # both archives, in dist/
scripts/check-archives.sh
```

The releases are made with these scripts [on GitHub Actions](.github/workflows/build.yml). The code and shaders come out the same on every machine; only the timestamp and checksum in the DLL's header change.

## Credits

- **[cyboman (zgauthier2000)](https://github.com/zgauthier2000/fsr4-shader-performance-overrides)**: the beta this is built on, the `exact` and Lite DLLs in the packages, and the scenes and metrics most of the motion tests use.
- **[AMD FidelityFX SDK](https://github.com/GPUOpen-LibrariesAndSDKs/FidelityFX-SDK)**: FSR 4 itself, its network and the sample used to measure.
- **[Proton Wineland](https://github.com/nanomatters/proton-salkim)**: the DLL swap that makes this work without touching a game.
- **[OptiScaler](https://github.com/optiscaler/OptiScaler)**: the plugin interface.
- **[NoExcuse-SR by versodv](https://github.com/versodv/noexcuse-sr)**: compared here. None of its code or files are used.
- **[bbport](https://github.com/deadinside28/bloodborne_pc)**: the tools behind cyboman's rewritten model passes.
- **[Intel Sponza](https://www.intel.com/content/www/us/en/developer/topic-technology/graphics-processing-research/samples.html)** by Frank Meinl and others, 2022: the scene in the pictures and most of the tests.
- Ideas behind the rules: the line locks of AMD's [FSR 2](https://github.com/GPUOpen-Effects/FidelityFX-FSR2) and Brian Karis's [High Quality Temporal Supersampling](https://de45xmedrsdbp.cloudfront.net/Resources/files/TemporalAA_small-59732822.pdf).

## License

[GPL-2.0-or-later](LICENSE), like cyboman's project. The packages also hold AMD files under AMD's own MIT-type license; [NOTICE.md](NOTICE.md) lists the origin and license of every file. Not affiliated with or
endorsed by AMD. AMD, FidelityFX, FSR and Radeon are trademarks of Advanced Micro Devices, Inc.
