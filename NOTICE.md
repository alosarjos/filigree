# Notice

Filigree (called fsr4-override until 0.0.1) is an **unofficial, modified build of [cyboman's FSR 4 beta 4](https://github.com/zgauthier2000/fsr4-shader-performance-overrides)**. It is not provided or endorsed by cyboman,
AMD, OptiScaler or the Proton Wineland project. Please report its bugs in [this repository](https://github.com/alosarjos/filigree/issues), not to them.

The code of this project is under the **GNU General Public License, version 2 or later** (`LICENSE`, or `LICENSE.txt` in the release archives), like the project it
derives from. The source of the upscaler in every release, with the scripts that build it, is the tag of the same version in <https://github.com/alosarjos/filigree>. The parts whose source is
elsewhere, or that their author published only in compiled form, are listed under "Where the rest of the source is".

## Files in the release archives

| File | What it is | Origin and license |
|---|---|---|
| `amd_fidelityfx_upscaler_dx12.dll`, `cyboman.asi` | The upscaler built from this repository (the two are the same file in the OptiScaler package). **Not an AMD file.** | cyboman's beta 4 with the changes listed below, GPL-2.0-or-later. Contains parts of AMD's FSR 4, see "AMD's parts" |
| `amd_fidelityfx_upscaler_dx12_exact.dll`, `…_exact_rx7000.dll`, `…_exact_rx6000.dll`, `…_exact_igpu-rdna2.dll`, `…_lite.dll` | cyboman's `exact` builds. They run whatever the upscaler above does not handle. **Not AMD files.** | Unchanged from cyboman's release [`beta-lossy-2026-12-26`](https://github.com/zgauthier2000/fsr4-shader-performance-overrides/releases/tag/beta-lossy-2026-12-26), first published in `dll-2026-11-22`. Modified versions of AMD's `amd_fidelityfx_upscaler_dx12.dll` 4.1.1.2740. cyboman's changes: GPL-2.0-or-later; AMD's parts: AMD's license below |
| `amd_fidelityfx_loader_dx12.dll`, `amd_fidelityfx_framegeneration_dx12.dll`, `amd_fidelityfx_denoiser_dx12.dll`, `amd_fidelityfx_radiancecache_dx12.dll` (Proton Wineland package only) | AMD's own DLLs, needed because Wine replaces the set as a whole | Unmodified, signed by AMD, from [FidelityFX SDK 2.4.0](https://github.com/GPUOpen-LibrariesAndSDKs/FidelityFX-SDK/tree/7539ae8b6568ad29ed78a753404351daf3b5cca7/Kits/FidelityFX/signedbin). AMD's license below |
| `cyboman-fsr4.ini` | Settings | cyboman's file with the keys of this project added, GPL-2.0-or-later |

### The version data of the Proton Wineland DLL

`amd_fidelityfx_upscaler_dx12.dll` in the **Proton Wineland** package carries AMD's CompanyName and ProductName and the version **4.1.1.9999**. Wineland's loader only replaces a
game's FidelityFX DLL by one with those names and a version that is not older. That is the only reason: the file is not made, signed or endorsed by AMD, and AMD has
not published a version 4.1.1.9999. The same DLL in the OptiScaler package has no version data.

## Changes made to cyboman's beta 4

Base: branch `lossy-beta`, commit [`a05b1a2`](https://github.com/zgauthier2000/fsr4-shader-performance-overrides/tree/a05b1a2ae002dcda5568778c22ccd59d0867a094/research/lossy-beta) (2026-12-26), without its Vulkan build.
This repository started from beta 3 (commit [`7f6b851`](https://github.com/zgauthier2000/fsr4-shader-performance-overrides/tree/7f6b85189d37c462a7db14bc7c1f3f3f36d1987b/research/lossy-beta), 2026-12-05), imported unmodified in the first commit; beta 4's
changes were merged later. Changes by alosarjos; the git history has the details:

| Date | Change | Files in `research/lossy-beta/` |
|---|---|---|
| 2026-12-12 | Keeps its own passes when the game chains version descriptors, as Cyberpunk 2077 does | `fsr4_lossy_beta.cpp` |
| 2026-12-12 | Uses the rewritten model passes of cyboman's `exact` build | `build.sh`, `use_exact_overrides.py` (new) |
| 2026-12-12 | Extra compiler flags for diagnostic builds | `build.sh` |
| 2026-12-22 | The five motion rules | `fsr4_lossy_beta.cpp`, `shaders/final.hlsl`, `shaders/motion_depth.hlsl` (new), `build.sh`, `order.txt` |
| 2026-12-23 | The four detail rules | `fsr4_lossy_beta.cpp`, `shaders/final.hlsl`, `shaders/sharpen.hlsl` (new), `build.sh`, `order.txt` |
| 2026-12-23 | The `Preset` setting: `fast`, `medium` or `quality` | `fsr4_lossy_beta.cpp` |
| 2026-12-26 | Beta 4's changes merged. Its exception for thin bright lines is not in the passes with Filigree's rules, where `ThinHistory` does that work | `build.sh`, `fsr4_lossy_beta.cpp`, `shaders/final.hlsl`, `shaders/final_skipped.hlsl`, `prepass/`, `README.md` |

The version name the DLL reports is still cyboman's, `4.1.2-beta4-cyboman`. This build is recognised by the line `Filigree: preset …` in `cyboman-fsr4.log`.

## Third-party parts

- **cyboman** (zgauthier2000), GPL-2.0-or-later: everything in `research/lossy-beta/` and `windows/` except as noted, including CyboCap's capture code (`beta2/capture.inc`,
  and `beta2/gpupack_dxil.h`, its compiled shader).
- **The prepass.** The four prepass shaders in `prepass/` (`ourpre_0x0`, `0x8`, `0x20` and `0x28`, `.dxil`) are cyboman's, unchanged. cyboman publishes them in compiled form only.
- **bbport** ([deadinside28/bloodborne_pc](https://github.com/deadinside28/bloodborne_pc)), GPL-2.0-or-later: the scripts in `windows/dxil/`, which made the shaders in `windows/prebuilt/fsr4-overrides/`,
  are adapted from it. See `windows/prebuilt/NOTICE.md` in the repository.
- **FidelityFX Super Resolution 1** (its sharpening, RCAS), Copyright (c) Advanced Micro Devices, Inc., MIT license (text below, AMD's): `shaders/sharpen.hlsl` is a rewrite of that filter with one rule added.
- **Pictures in the documentation** (`docs/img/*.png`, `*.gif`; not in the release archives): stills of AMD's FSR sample, which shows Intel's Sponza scene by Frank Meinl and others, 2022, and synthetic scenes made with its textures.
  From the [Intel Sample Library](https://www.intel.com/content/www/us/en/developer/topic-technology/graphics-processing-research/samples.html), offered there for personal and educational use. The project's license does not cover them.
- **OptiScaler's plugin header** (`optiscaler_plugin.h`), Copyright (c) 2026 OptiScaler contributors, MIT license (text below).
- **llvm-mingw's runtime libraries**, linked statically into the upscaler: libc++, libunwind and compiler-rt (Apache-2.0 with LLVM exceptions) and the mingw-w64 runtime (Zope Public License 2.1 and
  public domain), <https://github.com/mstorsjo/llvm-mingw>.

## Where the rest of the source is

These parts are cyboman's, unchanged, and their source is not in this repository:

| Part | Source |
|---|---|
| `_exact*` DLLs | [`dll/`](https://github.com/zgauthier2000/fsr4-shader-performance-overrides/tree/a05b1a2ae002dcda5568778c22ccd59d0867a094/dll) (patches AMD's DLL) and [`windows/dxil/`](https://github.com/zgauthier2000/fsr4-shader-performance-overrides/tree/a05b1a2ae002dcda5568778c22ccd59d0867a094/windows/dxil) (makes the shaders) in cyboman's repository |
| `_lite` DLL | cyboman's [`dll/README.md`](https://github.com/zgauthier2000/fsr4-shader-performance-overrides/tree/a05b1a2ae002dcda5568778c22ccd59d0867a094/dll/README.md) says that the tools that build the Lite DLLs are not published yet |
| `beta2/gpupack_dxil.h` | [`src/shaders/gpupack.hlsl`](https://github.com/zgauthier2000/cybocap/blob/376174ce50933189a66fe11a56d212d30cf7dab6/src/shaders/gpupack.hlsl) in CyboCap |
| The four `ourpre_*` prepass shaders | Published by cyboman in compiled form only |

## AMD's parts

The upscaler contains compute shaders and network weights from AMD's FSR 4.1.1 DLL (`amd_fidelityfx_upscaler_dx12.dll` 4.1.1.2740 of FidelityFX SDK 2.3.0, commit
[`60f4ea8`](https://github.com/GPUOpen-LibrariesAndSDKs/FidelityFX-SDK/tree/60f4ea81909200d8542eca14dccb2628b763a9a3), including its prepass and sharpening shaders) and from AMD's FSR 4.1.2 Lite model, some unchanged and some rewritten by
cyboman, and it is built with AMD's FidelityFX API headers. AMD's own files are not in the source repository: the build downloads them from AMD and checks their SHA-256.

AMD's SDK license (`docs/license.md` in the FidelityFX SDK, both versions) lists those DLLs and headers among the files that are subject to this license:

> Copyright (C) Advanced Micro Devices, Inc.
>
> Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the “Software”), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:
>
> The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.
>
> THE SOFTWARE IS PROVIDED “AS IS”, WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

AMD, FidelityFX, FSR and Radeon are trademarks of Advanced Micro Devices, Inc. They are used here only to say what this software works with.

## MIT license (OptiScaler's plugin header)

> Copyright (c) 2026 OptiScaler contributors
>
> Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:
>
> The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.
>
> THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
