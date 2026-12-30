# HER2 scoring from membrane stain

**Live demo:** https://digital-pathology-her2.vercel.app

Reads the brown ring around each cell in a HER2 slide image and applies the published rule:
**0, 0+ (ultralow), 1+, 2+ or 3+**, with an H-score beside it. Python code, a web demo with the same
numbers, and a plain-English lesson.

> Research demo, not a diagnosis. It counts every nucleus it finds, not only tumor cells.

## What came out

Tested on **210 slides** from Kazakhstan that were not used for tuning:

| | This program | Average stain alone |
|---|---|---|
| Same score as the laboratory | 79% | 72% |
| Within one step | 97% | 97% |
| Weighted kappa (95% interval) | 0.88 (0.83 to 0.92) | 0.85 (0.80 to 0.90) |

**The faint end is the shaky end.** When the stain is 10% lighter or darker, 4.5 of 100 cases cross one
of the two lines around ultralow, against 1.9 for the two lines around 2+. Whether a case is null or
ultralow also depends on how much stain is written off as noise, and no public data set labels that
split. **The null and ultralow calls are unvalidated.**

All numbers: [results/metrics.md](results/metrics.md). To learn the topic: [docs/lesson.md](docs/lesson.md).

## Try it

```bash
pip install -e ".[dev]"
her2score web/samples/HER2_050.jpg     # one or more fields of one case, 40x scan
pytest                                 # needs Node.js for the web checks
python -m http.server -d web           # then open http://localhost:8000
```

## How it works

1. Split the color into a blue map (nuclei) and a brown map (HER2), in optical density.
2. Find nuclei as blue blobs.
3. From each nucleus look outward in 24 directions and note the brownest point before the next cell.
4. Completeness = share of directions that are stained. Intensity = average of the stained ones.
5. Count the cells of each kind and apply the ASCO/CAP rule.

Five numbers stand in for the guideline's words "faint", "intense" and "complete". They were chosen on
208 other slides and live in [`src/her2score/params.json`](src/her2score/params.json).

## Folders

| Folder | What is in it |
|---|---|
| [src](src) | The scorer: 4 short files |
| [web](web) | The demo page. Deploy steps: [DEPLOY.md](DEPLOY.md) |
| [scripts](scripts) | Download, tune, evaluate, report |
| [results](results) | Metrics, one row per test case, two pictures |
| [docs](docs) | Lesson and sources |
| [tests](tests) | Rules, Python against JavaScript, stored numbers |
| [data](data) | Where the images come from, and their licenses |

What is done and what is not: [STATUS.md](STATUS.md).

## Part of a series

One of eight research demos on digital scores in cancer pathology. All of them are on [one page](https://digital-pathology-score.vercel.app).
