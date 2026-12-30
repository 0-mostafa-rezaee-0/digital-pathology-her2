# Results

Written by `scripts/report.py` from `metrics.json`. Do not edit by hand.

## Agreement with the laboratory score, ADEL test half

Settings were chosen on 208 other slides. The test half was then scored with them frozen.
1,282,120 cells. Weighted kappa: 1 is perfect, 0 is chance; big misses cost more.

| Method | n | Weighted kappa (95% CI) | Same category | Within one step | Kappa at 0/1+, 1+/2+, 2+/3+ |
| --- | --- | --- | --- | --- | --- |
| **Membrane rule (this project)** | 210 | 0.88 (0.83 to 0.92) | 79% | 97% | 0.83 / 0.81 / 0.79 |
| Average stain, three cut-offs | 210 | 0.85 (0.80 to 0.90) | 72% | 97% | 0.79 / 0.80 / 0.66 |
| Logistic regression, 27 numbers | 210 | 0.84 (0.78 to 0.89) | 70% | 96% | 0.59 / 0.82 / 0.82 |
| Membrane rule tuned in Malaysia | 210 | 0.86 (0.80 to 0.90) | 73% | 97% | 0.70 / 0.82 / 0.78 |

Weighted kappa of the membrane rule minus each rival, on the same cases:

| Rival | Difference (95% CI) |
| --- | --- |
| Average stain | 0.028 (0.005 to 0.054) |
| Logistic regression | 0.042 (-0.001 to 0.091) |
| Malaysian settings | 0.021 (-0.002 to 0.045) |

The margins are small. The test half also happened to be the easier one: mean boundary kappa is
0.81 there and
0.75 at best on the calibration half.

### Where the calls fall

|  | Call 0 | Call 0+ | Call 1+ | Call 2+ | Call 3+ |
| --- | --- | --- | --- | --- | --- |
| Lab 0 | 39 | 25 | 1 | 4 | 0 |
| Lab 1+ | 3 | 6 | 30 | 12 | 0 |
| Lab 2+ | 0 | 1 | 2 | 33 | 2 |
| Lab 3+ | 0 | 1 | 0 | 12 | 39 |

The laboratory's 0 covers both 0 and 0+, so the first two columns cannot be checked against it.

## The other collection, HER2-IHC-40x test images

| Method | n | Weighted kappa (95% CI) | Same category | Within one step | Kappa at 0/1+, 1+/2+, 2+/3+ |
| --- | --- | --- | --- | --- | --- |
| Membrane rule tuned there | 1665 | 0.95 (0.95 to 0.96) | 84% | 100% | 0.82 / 0.89 / 0.94 |
| Membrane rule tuned on ADEL | 1665 | 0.91 (0.90 to 0.92) | 73% | 99% | 0.67 / 0.77 / 0.96 |

Read these with care. The makers removed patches whose colors did not match their class, so the
hard images are gone. No slide numbers were published, so patches of one slide cannot be grouped and
the intervals are too narrow. 182 patches with fewer than 10 cells were
skipped.

## Which boundary is least stable?

![Crossings at each boundary, and null against ultralow by noise floor](stability.png)

Crossings per 100 test cases. The last column is the two faint boundaries together minus the two
upper ones together, with a 95% interval.

| Small change | 0 / 0+ | 0+ / 1+ | 1+ / 2+ | 2+ / 3+ | Faint minus upper |
| --- | --- | --- | --- | --- | --- |
| Stain 5% lighter or darker | 1.0 | 1.2 | 0.7 | 0.2 | 1.2 (-0.5 to 2.9) |
| Stain 10% lighter or darker | 2.6 | 1.9 | 1.0 | 1.0 | 2.6 (0.2 to 5.0) |
| Stain 20% lighter or darker | 6.7 | 3.8 | 2.9 | 3.1 | 4.5 (0.7 to 8.3) |
| Another of the 16 best settings | 5.7 | 4.0 | 1.7 | 1.6 | 6.4 (3.3 to 9.4) |
| Score 5 of the 20 fields | 3.8 | 2.9 | 2.8 | 1.8 | 2.0 (-0.3 to 4.3) |

The boundaries around ultralow move more in all five tests. The interval stays above zero in three.

How many test cases are null and how many ultralow, if stain in a few cells is ignored as noise
(the same floor also applies to intense cells, so the totals shift slightly):

| Ignored | 0 (null) | 0+ (ultralow) |
| --- | --- | --- |
| up to 0% of cells | 1 | 66 |
| up to 0.5% of cells | 32 | 43 |
| up to 1% of cells | 42 | 33 |
| up to 2% of cells | 56 | 19 |
| up to 5% of cells | 71 | 6 |

## H-score beside the category

By laboratory score: lower quartile, median, upper quartile.

| Lab score | 25% | Median | 75% |
| --- | --- | --- | --- |
| 0 | 0 | 1 | 2 |
| 1+ | 12 | 26 | 53 |
| 2+ | 67 | 97 | 127 |
| 3+ | 100 | 148 | 199 |

By the program's own call: lowest, median, highest.

| Call | Lowest | Median | Highest |
| --- | --- | --- | --- |
| 0 | 0 | 0 | 1 |
| 0+ | 1 | 2 | 11 |
| 1+ | 11 | 24 | 59 |
| 2+ | 16 | 77 | 158 |
| 3+ | 87 | 173 | 273 |

The ranges of 1+, 2+ and 3+ overlap. H-score counts how many cells are stained and how darkly. It
does not see whether the membrane is complete, so one H-score can belong to several categories.

## What the slides could not decide

The 16 best settings of 1,600 gave almost the same agreement on the calibration half
(mean boundary kappa 0.734 to
0.753), yet they differ:

| Setting | Chosen | Lowest of the 16 | Highest of the 16 |
| --- | --- | --- | --- |
| visible | 0.118 | 0.09 | 0.21 |
| moderate | 0.338 | 0.22 | 0.59 |
| strong | 0.713 | 0.56 | 0.93 |
| complete | 0.742 | 0.45 | 0.96 |
| touched | 0.154 | 0.10 | 0.42 |

## What goes wrong

![Stained islands in pale tissue, granules inside cells, torn tissue](what_goes_wrong.jpg)

Left, HER2_259: lab 3+, call 0+. Small dark tumor islands in a field of normal cells. The program
divides by every cell, so 10% is never reached. Middle, HER2_336: lab 3+, call 2+. Much of the
brown sits in granules inside the cells. Right, HER2_282: lab 0, call 2+. Torn tissue holds stain at
its edges.
