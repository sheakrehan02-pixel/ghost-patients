# Ghost Patients

Checks a table of patients for signs that it was made by a random number generator.

Popular "patient" datasets on Kaggle get used in medical papers. In 2026, [Gibson, White and Barnett](https://doi.org/10.1186/s12916-026-04981-y) traced two of doubtful origin into 125 published prediction models. Finding that took people reading papers. This tool looks at the numbers themselves, takes seconds, and needs no trusted copy to compare with.

**In a browser:** open `docs/index.html` and choose a CSV file. Nothing is uploaded. The page has no server.

**In a terminal:**

```
pip install -r requirements.txt
python -m ghost_patients patients.csv
```

```
alzheimers_disease_data.csv: 2,149 rows, 35 columns
Verdict: Looks generated

  [x] Nothing is related: 1% of 528 column pairs are related. In real tables of people, age, weight, blood pressure and illness move together.
  [x] Flat measurements: 15 of 15 measurements are spread evenly from lowest to highest. Bodies bunch around a middle value.
```

## The idea

Bodies are connected. Older people have higher blood pressure, and heavier people have more diabetes. If someone fills each column on its own, those links vanish, and no amount of realistic-looking numbers brings them back.

| Sign | Weight |
|---|---|
| Fewer than 5% of column pairs are related | Strong |
| 5% or more of rows sit exactly between two other rows | Strong |
| Most measurements are flat instead of bell-shaped or skewed | Strong |
| Categories have the same number of people in every group | Note only |
| Most measurements carry six or more decimals | Note only |
| 30% or more of rows are copies | Note only |

A table with fewer than six comparable column pairs gets "Not enough columns to tell".

"Looks generated" needs the first sign and one more. A strong sign alone gives "Look closer".

## Invented rows inside a real table

Many projects pad a small group with a method called SMOTE before training a model. It picks two real patients and invents a third part of the way between them. The invented patient stops at the same fraction in every column, and chance doesn't do that. So the tool can point at one: "Row 954 is 67% of the way from row 546 to row 44 in every number."

This matters most when padding happens before the data is split for testing. The model is then graded on patients who don't exist, built from ones it has already seen.

## How well it works

**It rarely accuses honest data.** On 846 tables from 93 R packages, it said "Looks generated" once and "Look closer" six times. The loud mistake was a rapeseed field trial, a planned experiment where columns are meant to be unrelated.

**It finds padding and measures it.** I padded five real medical tables with the standard library's three methods. All 15 were caught. In the Framingham data, 41% of rows were invented and the tool said 39%. On 586 ordinary tables that it could judge, it raised no false alarm.

**It found padding nobody told it about.** One public asthma project here has invented rows in its training file and in its test file. Another script in the same project pads first and splits second.

**Rounding hides it.** At three decimals it still caught 9 of the 15. At one decimal it caught only two.

**It only catches careless fakes.** It flagged all four of the Kaggle health tables here whose columns were filled separately. It missed all 12 tables in the same R collection that are labelled simulated or fake, because their authors built the links in on purpose. It also misses the stroke dataset questioned in the paper above.

So "No sign found" is not a certificate. Details and every miss are in [benchmark/RESULTS.md](benchmark/RESULTS.md).

The browser version repeats the same checks in JavaScript but picks its own random sample of files over 2,000 rows. It gave a different verdict on 1 of the 858 tables in this collection: "Look closer" instead of "No sign found" for a table of German football results.

## Prior work

The Alzheimer's file in the example isn't a new catch. Its own Kaggle page says it's synthetic, and [Chaudhari and colleagues](https://doi.org/10.62441/actainnovations.vi.2024) audited it in 2026. They pointed out the flat columns, plus 186 people whose lower blood pressure number is as high as the upper one or higher.

Ganev and colleagues showed that SMOTE rows can be told apart by their geometry ([SMOTE and Mirrors](https://arxiv.org/abs/2510.15083), ICLR 2026), as a privacy attack. This tool uses the same fact for a different job: checking one unknown file, including files whose whole-number columns were chopped. The R package [integrity](https://cran.r-project.org/package=integrity) checks clinical trial data.

## What to do with a result

Treat it as a reason to ask the person who posted the data where, when and by whom it was collected. It is not proof of misconduct. Many made-up tables are honest teaching material that somebody else later mistook for patients.
