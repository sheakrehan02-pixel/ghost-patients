# Benchmark

## Tables that should pass

[Rdatasets](https://github.com/vincentarelbundock/Rdatasets) collects the example data shipped with R packages. I used every table with at least 300 rows and 5 columns that the checker could judge: 858 tables from 93 packages. Of those, 12 have titles saying they are simulated, hypothetical or fake, which leaves 846.

| Verdict | Tables | Share |
|---|---:|---:|
| Looks generated | 1 | 0.1% |
| Look closer | 6 | 0.7% |
| No sign found | 839 | 99.2% |

The seven are a rapeseed field trial, class sizes in Tennessee (STAR), food delivery times, two tables of US births per day, childhood cancer in Portugal and an energy survey. The verdict for every table is in `real_tables.csv`. Titles do not always admit that data is simulated, so a few of the 846 may not be real.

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

## Blended rows

Five real tables, padded with `imbalanced-learn` 0.14.2 (seed 0). Each number is the share of 200 sampled rows that the check called invented. 5% raises the flag.

| Table | Method | Really invented | As saved | 4 decimals | 3 decimals | 2 decimals | 1 decimal |
|---|---|---:|---:|---:|---:|---:|---:|
| Pima diabetes | SMOTE | 23% | 7% | 0% | 0% | 0% | 0% |
| | BorderlineSMOTE | 23% | 8% | 0% | 0% | 0% | 0% |
| | ADASYN | 21% | 5% | 0% | 0% | 0% | 0% |
| Framingham | SMOTE | 41% | 39% | 34% | 29% | 7% | 0% |
| | BorderlineSMOTE | 41% | 40% | 34% | 30% | 9% | 0% |
| | ADASYN | 41% | 42% | 35% | 30% | 11% | 0% |
| Breast cancer | SMOTE | 20% | 22% | 2% | 0% | 0% | 0% |
| | BorderlineSMOTE | 20% | 21% | 2% | 1% | 0% | 0% |
| | ADASYN | 21% | 21% | 1% | 1% | 1% | 0% |
| Cirrhosis | SMOTE | 41% | 38% | 38% | 31% | 6% | 0% |
| | BorderlineSMOTE | 41% | 41% | 38% | 31% | 6% | 0% |
| | ADASYN | 41% | 41% | 40% | 34% | 6% | 0% |
| Fetal monitoring | SMOTE | 57% | 41% | 25% | 27% | 18% | 3% |
| | BorderlineSMOTE | 57% | 52% | 46% | 38% | 26% | 7% |
| | ADASYN | 57% | 45% | 37% | 34% | 27% | 9% |

Pima is hard because only two of its eight columns have decimals, so there is little to check. Its ADASYN result sits right at the 5% line.

**False alarms:** 0 of the 586 ordinary and simulated tables that could be judged (four or more separate number columns, 200 or more rows). The cut-off was chosen with these tables in view. Each table had 200 rows tested. Only two had any suspicious rows, both below the 5% line: `Pollen` (2.5%), which is itself a made-up dataset from 1986, and `psid1` (0.5%).

**Found in the wild:** a public asthma project. Its padded training file scored 35% and its padded test file scored 20%. The unpadded pair scored 0%.

**Not caught:** the obesity table, 77% synthetic by its authors' own account. Its invented rows don't sit on straight lines. The authors used Weka, and I think it picks a new fraction for every column, but I haven't confirmed that in its code.

## What it cannot see

- **Fakes with links built in.** All 12 labelled simulations in Rdatasets got through.
- **Copies of real data with noise added.** `tests/test_checks.py` keeps this blind spot as a test.
- **Padding that was rounded** to one or two decimals, or made by a method other than straight-line blending.
- **Planned experiments.** A balanced design has unrelated columns on purpose.
- **Fewer than 300 rows.**

## Prior work

The R package [integrity](https://cran.r-project.org/package=integrity) covers clinical trial data and asks the user to describe the trial. [SynthEval](https://github.com/msdakot/syntheval) and similar tools compare a synthetic table with the real one it came from. This checker is for the case where all you have is one file from the internet.
