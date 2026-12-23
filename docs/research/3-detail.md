# 3. Detail: sharper and closer to the reference

*December 23, 2026. Outcome: the `quality` version.*

The goal was a picture that is visibly sharper than `medium` and at least as steady, for at most 5 % more upscaler time. Sharpness had to come from detail that is really there: a picture that only *looks* crisp doesn't count. [experiments.tsv](../data/experiments.tsv)
has every experiment. Its numbers come from several sessions of one day, in which the same build moved by 0.01 dB and 0.02 ms at most.

## Measuring detail that is true

The old measure of detail, the mean strength of fine edges, also goes up with noise and with plain sharpening. So two more were added:

- **Detail error**: how far the finest detail of the picture is from the reference's (0 = the same, 1 = as bad as having none). Wrong detail raises it.
- **Specks**: isolated blinking dots that the reference doesn't have.

A check on known pictures came first:

| | Detail | Detail error |
|---|--:|--:|
| AMD's picture | 0.821 | 0.678 |
| `medium` | 0.603 | 0.697 |
| `medium`, sharpened once more | 0.782 | **0.710** |

The sharpened picture looks almost as detailed as AMD's by the old measure, and is the worst of the three by the new one. The numbers also showed that no amount of sharpening can bring `medium` more than 1 % closer. It had to find better detail.

## The leads

The history of cyboman's beta and of NoExcuse-SR ([related work](related-work.md)), together with the error analysis of the motion round, gave ten leads:

| | Lead | Outcome |
|---|---|---|
| 1 | A sharper filter for reading the history | **kept**, as six samples per axis (`FineHistory`) |
| 2 | A narrower filter for the new samples | no difference beyond noise |
| 3 | A larger share for the nearest new sample | **kept** with conditions (`Renew`) |
| 4 | A network grid finer than a third of the output | dropped: more detail, but not closer to the reference |
| 5 | Reading the network's answers with a sharper filter | dropped: no gain |
| 6 | More trust in the history where the samples agree with it | **kept** with conditions (`Trust`) |
| 7 | Savings to pay for a finer grid | not needed |
| 8 | Another rounding of the last layers | not tried |
| 9 | Training the last layers for this grid | +0.09 dB, below the 0.10 dB set as the minimum |
| 10 | Older ideas without a new reason | not retried |

## From `medium` to `quality`

What the main steps did in AMD's sample (1080p → 4K, against native 4K):

| Step | PSNR | Detail | Detail error | Specks | What it showed |
|---|--:|--:|--:|--:|---|
| `medium` | 35.73 dB | 0.603 | 0.697 | 12.8 | |
| A cubic with more overshoot for the history | 35.67 dB | 0.645 | 0.685 | 15.4 | sharper, but unstable when it is any stronger (33.48 dB) |
| **Six samples per axis** | 35.85 dB | 0.663 | 0.675 | 18.3 | the largest single gain: +0.86 dB in pans by fractions of a pixel |
| New samples count twice, everywhere | 35.88 dB | 0.639 | 0.684 | 17.0 | wires flicker 20 to 56 % more |
| Six samples, more trust | 35.94 dB | 0.643 | 0.671 | 15.8 | steadier wires |
| New samples ×3 only where the history was read between pixels, close to it and not on lines | 36.13 dB | 0.705 | 0.655 | 18.1 | the gain without the flicker |
| The limit for lone dots before sharpening | 36.11 dB | 0.710 | 0.656 | 7.1 | few specks, but see below |
| **Final form** | **36.03 dB** | **0.712** | **0.665** | **12.6** | gives up 0.1 dB in this scene to hold up in the others |

The last line is lower than the one before on purpose. The strongest settings were the best in the sample, and failed elsewhere:

| What went wrong | Where it showed | Fix |
|---|---|---|
| `Trust` delayed fades on flat surfaces by 16 % | fades | it now needs contrast around the pixel |
| Six samples kept stray dots alive in the history (+22 to +39 % specks) | wires, particles | a dot that stands out from all four sides now wears away |
| `Trust` on lines held on to wires that had moved | wires with their own motion | not on lines |
| `LoneDots` mistook distant texture for specks (−0.24 dB) | the new 3D scenes, with sharpening | the limit went from 0.02 to 0.1 |
| Coloured dots came out up to 1.17 times too bright | code review, then a test scene for it | each colour channel is judged on its own |
| An infinite value in the game's picture became an invalid pixel at 1440p | code review | such samples get no extra share |

## Training the last layers

AMD's network was trained for a grid 1.5 times finer than the one used here. So its last layers, the only part with few weights (a few thousand), were trained again on recorded inputs, in three rounds:

| Round | Gain on unseen pictures | On 3D scenes | Detail error |
|---|--:|--:|--:|
| 1: 12 training scenes, 300 steps | +0.078 dB | +0.27 dB | 0.611 → 0.607 |
| 2: 1500 steps, more freedom | +0.031 dB | worse | |
| 3: 16 training scenes, six of them 3D, 900 steps | +0.091 dB | +0.29 dB | 0.615 → 0.611 |

The minimum to go on was set at 0.10 dB before starting, because new weights carry risks that rules don't: nobody can say why they fail in a game, and there is no key to turn off a part of them. Round 3 came close, so this is the first place to look for more. The
weights were **not** used. All 12 passes and the last layers are AMD's.

## Result against `medium`

Measured before [the fix for 3D walks](2-motion.md#the-fix-for-3d-walks), which came later and improved both versions. The current numbers are in [BENCHMARKS.md](../BENCHMARKS.md).

| | Limit | Measured | |
|---|---|---|---|
| All detail rules off | bit-identical | bit-identical at 4K and 1440p | pass |
| Upscaler time: harness 4K / 1440p / sample | +5 % | +3.6 / +4.0 / +4.0 % | pass |
| Sample: detail | ≥ 0.64 | 0.712 | pass |
| Sample: detail error | lower | 0.697 → 0.665 | pass |
| Sample: PSNR / tPSNR | not lower | +0.29 / +0.31 dB | pass |
| Sample: specks | +5 % | 12.8 → 12.6 per million | pass |
| 40 synthetic scenes, 294 values | none more than 5 % worse | **1 worse**, 64 better, 229 the same | one miss |
| 8 new 3D scenes, 88 values | none more than 5 % worse | 0 worse, 19 better, 69 the same | pass |
| The same 8 with sharpening on, 88 values | none more than 5 % worse | 0 worse, 24 better, 64 the same | pass |

- **Time** was measured again later, together with all the other versions: +3.8 / +4.5 / +4.0 %, still inside the limit.
- **The miss:** specks around dark wires with their own motion in 4K Balanced, 56.1 → 59.1 per million (+5.3 %, where 5 % was the limit).
- With sharpening on, ten of the 40 scenes were measured again as an extra check. One of their 79 values is worse: wires in a pan by fractions of a pixel change 5.8 % more.
- For comparison, AMD's picture is better than `medium` in 179 of the 294 values and worse in 46.
- The 3D scenes were made after the rules were finished and were not used to tune them, except for the limit of `LoneDots`.

**What it doesn't reach.** In the eight new 3D scenes AMD's picture is still 0.8 to 1.6 dB closer to the truth than `medium`, and `quality` closes only up to 0.13 dB of that. Its large gains are in slow movement and in pans, where reading the history blurs the most.

## Still open

- Cables that drift slowly against their background are further from the truth with the motion rules than without: [the numbers](2-motion.md#the-fix-for-3d-walks).
- Train the last layers with more 3D material and test them in the full loop.
- Hold back lone dots in games that don't use FSR's sharpening. A pass of its own costs 8 %, too much.
- Judge the version by eye in several games.
