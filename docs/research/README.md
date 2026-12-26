# Research notes

How Filigree got to its three versions: what was measured, what was tried, what stayed and what was dropped, with the numbers. These are the working notes of the project, edited for reading.

| Page | Question | Outcome |
|---|---|---|
| [1. Speed](1-speed.md) | Can cyboman's beta 3 run faster with the same picture? | Yes, 3.4 % at 4K, bit for bit the same picture. This is **`fast`**, which has beta 4's picture since the move to beta 4 |
| [2. Motion](2-motion.md) | Why does thin detail flicker in motion, and can the last pass fix it? | Five rules, −29 to −83 % flicker on wires for 0.1 ms, and later a fix for 3D walks. This is **`medium`** |
| [3. Detail](3-detail.md) | Can the picture be sharper *and* closer to the reference for 5 % more time? | Four rules, +0.29 dB and 18 % more fine detail for about 4 %. This is **`quality`** |
| [Test method](test-method.md) | How is all of this measured, and how far can the numbers be trusted? | Programs, scenes, metrics, pass criteria and known weaknesses |
| [Related work](related-work.md) | What did cyboman, NoExcuse-SR, AMD and NVIDIA try, and what did they learn? | Dated decisions with their sources, and the leads that came out of them |

The results of the current versions are in [BENCHMARKS.md](../BENCHMARKS.md), and how the rules work is in [HOW-IT-WORKS.md](../HOW-IT-WORKS.md).

## Data

| File | Contents |
|---|---|
| [`data/benchmarks.json`](../data/benchmarks.json) | Speed and picture of ten variants, measured on two days. The README, BENCHMARKS.md and the charts take their numbers from it |
| [`data/scenes.tsv`](../data/scenes.tsv) | Every metric of every synthetic scene for beta 3, `fast`, `medium`, `quality` and AMD's picture |
| [`data/experiments.tsv`](../data/experiments.tsv) | The experiments of the detail round, one line each, with the reason for keeping or dropping them |

## What was learned

1. **The network was never the first thing to fix.** FSR 4's network only says how far to trust the old picture and which filter to use. Most of the flicker and much of the blur came from the pass that acts on its answers.
2. **Sharpening is not detail.** `medium` showed about half of the reference's fine detail, and scaling that up by any factor lowers the error by less than 1 %. Only detail that is in the right place helps, so every
   sharpness gain here was judged by its error and not by how crisp it looks.
3. **The history is read between its pixels about ten times before a new sample fades out of it.** Each read blurs a little. A better filter for that read was the largest single gain of the detail round, and no scene that moved
   by whole pixels could show it.
4. **A test scene hides what it doesn't contain.** Three times a new scene showed what all the others could not: pans by fractions of a pixel, 3D scenes with perspective, and coloured dots. The pass criteria grew each time.
   Comparing only with the last version hides things too: that the motion rules cost up to 0.5 dB in a 3D walk came out when `fast` was run on those scenes at the very end. [The fix](2-motion.md#the-fix-for-3d-walks) was then checked on six more scenes that had played no part in it.
5. **Few rules survive on their own.** Taking more of the new samples sharpened the picture and made wires flicker up to 56 % more. It became useful only where the history was read between pixels, and not on lines.
