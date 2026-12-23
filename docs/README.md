# Documentation

| Page | What is in it |
|---|---|
| [How it works](HOW-IT-WORKS.md) | One frame through the upscaler, why thin detail flickers and fine texture blurs, and what each rule does |
| [Benchmarks](BENCHMARKS.md) | Speed, picture and costs of the three versions next to AMD, cyboman and NoExcuse-SR |
| [Research notes](research/README.md) | The experiments behind each version, including the ones that failed, the test method and the related work |
| [For cyboman](FOR-CYBOMAN.md) | What was changed in cyboman's beta 3, commit by commit, and which parts could go back into it |
| [Release notes](releases) | What changed in each version |

## Data

| File | Contents |
|---|---|
| [`data/benchmarks.json`](data/benchmarks.json) | The numbers of the README, the benchmarks page and the charts |
| [`data/scenes.tsv`](data/scenes.tsv) | Every metric of every synthetic scene, for the three versions and AMD's picture |
| [`data/experiments.tsv`](data/experiments.tsv) | The experiments that led from `medium` to `quality`, one line each |

`scripts/charts.py` draws the charts in `img/` from `benchmarks.json`. The other pictures there are stills and crops of the measured runs.

To install and set it up, see the [README](../README.md) of the project.
