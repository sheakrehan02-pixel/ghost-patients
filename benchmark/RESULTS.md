# Benchmark

## Tables that should pass

[Rdatasets](https://github.com/vincentarelbundock/Rdatasets) collects the example data shipped with R packages. I used every table with at least 300 rows and 5 columns that the checker could judge: 858 tables from 93 packages. Of those, 12 have titles saying they are simulated, hypothetical or fake, which leaves 846.

| Verdict | Tables | Share |
|---|---:|---:|
| Looks generated | 1 | 0.1% |
| Look closer | 5 | 0.6% |
| No sign found | 840 | 99.3% |

The six are a rapeseed field trial, class sizes in Tennessee (STAR), food delivery times, US births per day, childhood cancer in Portugal and an energy survey. The verdict for every table is in `real_tables.csv`. Titles do not always admit that data is simulated, so a few of the 846 may not be real.

**These numbers are a little flattering.** I set the cut-offs while looking at these tables. I also demoted three signs to notes after seeing them fire on honest data.

## Health tables

| Table | What it is | Pairs related | Verdict |
|---|---|---:|---|
| Healthcare dataset (55,500) | Declared synthetic | 0% | Looks generated |
| Asthma disease data (2,392) | Kaggle | 0% | Looks generated |
| Alzheimer's disease data (2,149) | Declared synthetic | 1% | Looks generated |
| Heart attack risk (8,763) | Kaggle | 1% | Looks generated |
| Thyroid cancer risk (212,691)* | Kaggle | 9% | Look closer |
| Lung cancer survey (309) | Kaggle | 31% | No sign found |
| Sleep health and lifestyle (374) | Declared synthetic | 98% | **No sign found (missed)** |
| Stroke (4,981) | Origin questioned in print | 69% | **No sign found** |
| Obesity levels (2,111)* | 77% synthetic, by its authors | 85% | **No sign found (missed)** |
| Heart, Cleveland (303) | Real | 37% | No sign found |
| Pima diabetes (768) | Real | 72% | No sign found |
| BRFSS 2015 survey (253,680) | Real | 56% | No sign found |
| Framingham teaching data (4,240)* | Real | 55% | No sign found |
| Cirrhosis, Mayo Clinic (418)* | Real | 46% | No sign found |
| Breast cancer, Wisconsin (569)* | Real | 88% | No sign found |
| Fetal heart monitoring (2,126)* | Real | 96% | No sign found |
| NHANES subset (2,278)* | Real | 69% | No sign found |

\* Not looked at until the checks were written.

## What it cannot see

- **Fakes with links built in.** All 12 labelled simulations in Rdatasets got through.
- **Copies of real data with noise added.** `tests/test_checks.py` keeps this blind spot as a test.
- **Planned experiments.** A balanced design has unrelated columns on purpose.
- **Fewer than 300 rows.**

## Prior work

The R package [integrity](https://cran.r-project.org/package=integrity) covers clinical trial data and asks the user to describe the trial. [SynthEval](https://github.com/msdakot/syntheval) and similar tools compare a synthetic table with the real one it came from. This checker is for the case where all you have is one file from the internet.
