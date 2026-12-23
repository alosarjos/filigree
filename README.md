<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/img/banner-dark.svg">
    <img alt="fsr4-override: faster than AMD's FSR 4.1.2 on an RX 7800 XT, steadier in motion than the beta it is built on" src="docs/img/banner-light.svg" width="100%">
  </picture>
</p>

<p align="center">
  <a href="https://github.com/alosarjos/fsr4-override/releases"><img alt="Release" src="https://img.shields.io/github/v/release/alosarjos/fsr4-override?include_prereleases&label=release&color=0d9488"></a>
  <a href="https://github.com/alosarjos/fsr4-override/actions/workflows/build.yml"><img alt="Build" src="https://github.com/alosarjos/fsr4-override/actions/workflows/build.yml/badge.svg?branch=main"></a>
  <a href="LICENSE"><img alt="License: GPL-2.0-or-later" src="https://img.shields.io/badge/license-GPL--2.0--or--later-6366f1"></a>
  <img alt="Tested on RX 7800 XT, Linux" src="https://img.shields.io/badge/tested%20on-RX%207800%20XT%20%C2%B7%20Linux-59636e">
</p>

A replacement upscaler DLL for DirectX 12 games with FSR 4. It runs FSR 4.1.2's larger model on a coarser grid, so it costs about half as much as AMD's own DLL on a Radeon RX 7800 XT, and it adds
five **motion rules** that keep wires, railings and other thin detail from flickering when the camera moves.

It is for people with an RDNA 3 card who play **single-player** games and would trade a little sharpness for frame rate.

> [!IMPORTANT]
> This is an **unofficial, modified build of [cyboman's FSR 4 beta 3](https://github.com/zgauthier2000/fsr4-shader-performance-overrides)**. The upscaler is cyboman's work; this project adds the motion
> rules, one compatibility fix and a small speed-up. cyboman asks that no other project be based on the beta while it is still changing, so please don't take problems with this build there:
> [report them here](https://github.com/alosarjos/fsr4-override/issues).

## At a glance

Measured on an RX 7800 XT in AMD's FSR sample, 1080p → 4K, camera moving:

| Result | In numbers |
|---|---|
| **−53 %** upscaler time | 1.99 ms a frame instead of 4.21 ms with AMD's FSR 4.1.2 |
| **+33 %** frame rate | 146.5 FPS instead of 110.0 |
| **−83 %** flicker on thin wires | in a slow pan, against cyboman's beta 3 (synthetic scene) |
| **The price: a softer picture** | 0.603 of native's fine detail instead of 0.822 with AMD's, 35.74 dB instead of 35.96 dB |

## Before you use it

- **Never in online games or games with anti-cheat.** Modified game files can get your account banned.
- **It is lossy.** The picture is not AMD's. For AMD's exact picture at a better speed, use cyboman's [`exact` build](https://github.com/zgauthier2000/fsr4-shader-performance-overrides).
- **It is a beta of a beta.** It can crash or flicker, and it behaves differently from game to game.
- **Tested on one computer:** an RX 7800 XT under Linux with Proton Wineland. Windows, other cards and OptiScaler are untested.

## Download

Get the archive for your setup from the **[releases page](https://github.com/alosarjos/fsr4-override/releases)**:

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
   tar -C ~/.local/share -xf fsr4-override-*-proton-wineland.tar.xz
   ```
2. Put the folder's absolute path in `~/.config/proton/config.ini` (`~` does not work there):
   ```ini
   [global]
   WINE_FFX_PROVIDER = /home/YOU/.local/share/fsr4-override

   ; leave a game out: its Steam app id instead of APPID, and an empty value
   [steam:APPID]
   WINE_FFX_PROVIDER =
   ```
   For a single game, use its launch options instead: `WINE_FFX_PROVIDER=/home/YOU/.local/share/fsr4-override %command%`
3. Start the game and turn on FSR 4 in its settings.

**Check that it runs.** The last game that loaded it writes `cyboman-fsr4.log` in that folder:

| In the log | Meaning |
|---|---|
| `ini: motion rules: thin history 1, …` | this build is loaded, and not cyboman's own (both report the version `4.1.2-beta3-cyboman`) |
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

The DLL is the tested one without its version data, and these are the steps of cyboman's beta 3. You need a current [nightly of OptiScaler](https://github.com/optiscaler/OptiScaler-nightly/releases), a DirectX 12
game, a GPU with shader model 6.6 and the Microsoft Visual C++ runtime (2015-2022, x64; most games install it). Remove cyboman's own beta first, since the file names are the same, and use **one** of these:

| Way | Steps |
|---|---|
| **A. Custom upscaler folder** | Copy all `.dll` files and `cyboman-fsr4.ini` to `custom\cyboman\ffx\` in OptiScaler's folder, then pick **cyboman** in its upscaler list. Nothing is replaced. |
| **B. Replace the FSR 4 file** | Back up OptiScaler's `amd_fidelityfx_upscaler_dx12.dll`, then copy all `.dll` files and the ini next to it. To undo it, put the backup back. |
| **C. ASI plugin** | Copy `cyboman.asi` to OptiScaler's `plugins` folder, and the `_exact` and `_lite` DLLs and the ini to `plugins\cyboman\`. Set `LoadAsiPlugins=true` in `OptiScaler.ini` and pick **cyboman-asi**. |

</details>

## How it compares

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/speed-dark.svg">
  <img alt="Upscaler time per frame: cyboman beta 3 1.96 ms, fsr4-override 1.99, NoExcuse FSR4- Lite 2.03, NoExcuse FSR4- 2.46, cyboman exact 3.26, NoExcuse FSR4+ 3.50, AMD 4.1.2 4.21" src="docs/img/speed-light.svg" width="860">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/tradeoff-dark.svg">
  <img alt="PSNR and fine detail against upscaler time. The numbers are in the table below" src="docs/img/tradeoff-light.svg" width="860">
</picture>

| | FPS | Upscaler | PSNR | tPSNR | Detail |
|---|--:|--:|--:|--:|--:|
| AMD FSR 4.1.2, official (INT8) | 110.0 | 4.21 ms | 35.96 dB | 32.96 dB | 0.822 |
| cyboman `exact` | 123.0 | 3.26 ms | 35.96 dB | 32.96 dB | 0.822 |
| cyboman beta 3, Full model | 146.7 | 1.96 ms | 35.62 dB | 32.61 dB | 0.608 |
| NoExcuse-SR `FSR4+` | 119.6 | 3.50 ms | 36.08 dB | 33.09 dB | 0.782 |
| NoExcuse-SR `FSR4-` | 136.9 | 2.46 ms | 35.17 dB | 32.22 dB | 0.570 |
| NoExcuse-SR `FSR4- Lite` | 145.8 | 2.03 ms | 34.96 dB | 32.02 dB | 0.528 |
| **fsr4-override** | **146.5** | **1.99 ms** | **35.74 dB** | **32.77 dB** | **0.603** |

PSNR compares each frame with a native 4K one, tPSNR compares the changes between frames, and detail is the sharpness left (1 = native). Keep in mind:

- The rows come from separate sessions. Beta 3's speed was measured ten days earlier with an older Proton, so its 0.03 ms lead is not exact.
- The native reference uses AMD's model, which favors AMD, cyboman and this build over NoExcuse-SR.
- One card and one scene.

### In motion

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/motion-dark.svg">
  <img alt="Flicker and ghosting relative to cyboman beta 3 as 100, for AMD 4.1.2 and fsr4-override: wires in a slow pan 18 and 17, in a fast pan 24 and 31, fine stripes 23 and 73, railing 94 and 41, background 61 and 77, ghost outline 66 and 66" src="docs/img/motion-light.svg" width="860">
</picture>

These are synthetic scenes whose true picture is known. AMD's bars were measured with cyboman's `exact`, which gives the same picture. NoExcuse-SR was not measured here.

**What the rules cost.** Right after a sudden drop of light the picture is slightly too bright (0.56 levels of 255 instead of 0.31), fades in a pan lag up to 4.5 % longer, and dark wires that move
against their background flicker less but end up 3.6 % further from the true picture. And numbers are not eyes: playing, I found the result similar to the same build without the rules, perhaps a bit smoother.

All the tables, the method and the limits are in **[docs/BENCHMARKS.md](docs/BENCHMARKS.md)**.

## The five motion rules

They are on by default. Each one has a key in `cyboman-fsr4.ini` (`1` = on, `0` = off); restart the game after a change.

| Key | What it does |
|---|---|
| `ThinHistory` | A line thinner than a sample stays in the history when the new samples miss it |
| `Uncovered` | An area that a moving object has just uncovered starts afresh, without the object's trail |
| `LineLock` | A line seen on two frames or more is kept while the samples miss it |
| `Steady` | In areas with detail, a change is shown one frame later, which holds back most flashes of a single frame. Also a strength: `0.5` is half |
| `Outlines` | Thin things that move against their background, such as cables on the sky, keep their own history |

With all five at `0` the picture is bit for bit cyboman's beta 3. The rules need `Skip=0`, the default. The other settings are cyboman's and are explained in the file.

## How it works

FSR 4's network never outputs a color. For each spot it says how far to trust the previous picture and which filter to use on the new samples, and a last pass blends the two at full size.

- **cyboman's beta 3** runs AMD's network on a third of the output size instead of half, with its own last pass. That is where the speed comes from.
- **The weak spot is that last pass.** It limits the old picture to the colors of the new samples wherever something moves. A wire thinner than a sample is missed on some frames, so it gets cut out of
  the picture and comes back later: flicker.
- **The motion rules** keep last frame's depth, so the pass knows what the old picture shows at each spot and can decide when it is safe to keep it. They cost about 0.1 ms at 4K.

The long version, with the measurements that led to each rule: **[docs/HOW-IT-WORKS.md](docs/HOW-IT-WORKS.md)**.

## Build it yourself

On Linux with `bash`, `curl`, `git`, `python3`, `tar`, `xz` and `7z`:

```sh
git clone https://github.com/alosarjos/fsr4-override && cd fsr4-override
scripts/fetch.sh            # compilers and AMD's and cyboman's files, pinned by SHA-256
scripts/build.sh            # the DLL, in build/out/ and build/stamped/
scripts/package.sh 0.0.1    # both archives, in dist/
scripts/check-archives.sh
```

The releases are made with these scripts [on GitHub Actions](.github/workflows/build.yml). The code and shaders come out the same on every machine; only the timestamp and checksum in the DLL's header change.

## Credits

- **[cyboman (zgauthier2000)](https://github.com/zgauthier2000/fsr4-shader-performance-overrides)**: the beta 3 this is built on, the `exact` and Lite DLLs in the packages, and the scenes and metrics most of the motion tests use.
- **[AMD FidelityFX SDK](https://github.com/GPUOpen-LibrariesAndSDKs/FidelityFX-SDK)**: FSR 4 itself, its network and the sample used to measure.
- **[Proton Wineland](https://github.com/nanomatters/proton-salkim)**: the DLL swap that makes this work without touching a game.
- **[OptiScaler](https://github.com/optiscaler/OptiScaler)**: the plugin interface.
- **[NoExcuse-SR by versodv](https://github.com/versodv/noexcuse-sr)**: compared here. None of its code or files are used.
- **[bbport](https://github.com/deadinside28/bloodborne_pc)**: the tools behind cyboman's rewritten model passes.
- Ideas behind the rules: the line locks of AMD's [FSR 2](https://github.com/GPUOpen-Effects/FidelityFX-FSR2) and Brian Karis's [High Quality Temporal Supersampling](https://de45xmedrsdbp.cloudfront.net/Resources/files/TemporalAA_small-59732822.pdf).

## License

[GPL-2.0-or-later](LICENSE), like cyboman's project. The packages also hold AMD files under AMD's own MIT-type license; [NOTICE.md](NOTICE.md) lists the origin and license of every file. Not affiliated with or
endorsed by AMD. AMD, FidelityFX, FSR and Radeon are trademarks of Advanced Micro Devices, Inc.
