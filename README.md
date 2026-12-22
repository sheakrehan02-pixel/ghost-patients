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
| Most measurements are flat instead of bell-shaped or skewed | Strong |
| Categories have the same number of people in every group | Note only |
| Most measurements carry six or more decimals | Note only |
| 30% or more of rows are copies | Note only |

A table with fewer than six comparable column pairs gets "Not enough columns to tell".

"Looks generated" needs the first sign and one more. A strong sign alone gives "Look closer".

## How well it works

**It rarely accuses honest data.** On 846 tables from 93 R packages, it said "Looks generated" once and "Look closer" five times. The loud mistake was a rapeseed field trial, a planned experiment where columns are meant to be unrelated.

**It only catches careless fakes.** It flagged all four of the Kaggle health tables here whose columns were filled separately. It missed all 12 tables in the same R collection that are labelled simulated or fake, because their authors built the links in on purpose. It also misses the stroke dataset questioned in the paper above.

So "No sign found" is not a certificate. Details and every miss are in [benchmark/RESULTS.md](benchmark/RESULTS.md).

The browser version repeats the same checks in JavaScript but picks its own random sample of files over 2,000 rows. It gave a different verdict on 2 of the 858 tables in this collection, both of them "Look closer" instead of "No sign found".

## What to do with a result

Treat it as a reason to ask the person who posted the data where, when and by whom it was collected. It is not proof of misconduct. Many made-up tables are honest teaching material that somebody else later mistook for patients.
