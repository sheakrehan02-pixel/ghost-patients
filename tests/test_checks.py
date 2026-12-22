import numpy as np
import pandas as pd
import pytest

from ghost_patients import inspect, text_report, verdict


def random_patients(n=1500, seed=1):
    """Every column drawn on its own, the way the careless datasets are made."""
    r = np.random.default_rng(seed)
    return pd.DataFrame({
        "PatientID": np.arange(n), "Age": r.integers(60, 91, n), "BMI": r.uniform(15, 40, n),
        "SystolicBP": r.integers(90, 180, n), "Cholesterol": r.uniform(150, 300, n),
        "Sex": r.integers(0, 2, n), "Smoker": r.integers(0, 2, n), "Diet": r.choice(["good", "fair", "poor"], n)})


def body_patients(n=1500, seed=1):
    """A crude body: pressure rises with age and weight, and illness follows both."""
    r = np.random.default_rng(seed)
    age = np.clip(r.normal(58, 14, n), 20, 95).round()
    bmi = r.normal(27, 4.5, n).round(1)
    sbp = (92 + 0.5 * age + 0.9 * (bmi - 27) + r.normal(0, 13, n)).round()
    chol = (150 + 0.8 * age + r.normal(0, 32, n)).round()
    sick = (r.random(n) < 1 / (1 + np.exp(-(sbp - 150) / 10))).astype(int)
    smoker = (r.random(n) < np.where(age < 50, .28, .12)).astype(int)
    meds = (r.random(n) < .1 + .6 * sick).astype(int)
    return pd.DataFrame({"Age": age, "BMI": bmi, "SystolicBP": sbp, "Cholesterol": chol,
                         "Heart disease": sick, "Smoker": smoker, "On medication": meds})


@pytest.mark.parametrize("seed", range(5))
def test_columns_drawn_separately_are_caught(seed):
    t = random_patients(seed=seed)
    assert verdict(inspect(t), len(t)) == "Looks generated"


@pytest.mark.parametrize("seed", range(5))
def test_columns_that_move_together_are_not_accused(seed):
    t = body_patients(seed=seed)
    assert verdict(inspect(t), len(t)) == "No sign found"


def test_small_tables_get_no_verdict():
    t = random_patients(120)
    assert verdict(inspect(t), len(t)) == "Too few rows to tell"


def test_row_order_does_not_change_the_verdict():
    t = random_patients(5000)
    assert verdict(inspect(t.sample(frac=1, random_state=3)), len(t)) == "Looks generated"


def test_missing_values_and_text_columns_do_not_break_it():
    t = body_patients()
    t.loc[::7, "BMI"] = np.nan
    t["Name"] = [f"person {i}" for i in range(len(t))]
    t["Empty"] = np.nan
    assert "No sign found" in text_report("t", t)


def test_a_careful_fake_gets_through():
    """A known blind spot, kept as a test so nobody forgets it."""
    r, real = np.random.default_rng(0), body_patients()
    copy = real.sample(len(real), replace=True, random_state=1).reset_index(drop=True)
    copy["SystolicBP"] += r.normal(0, 2, len(copy)).round()
    assert verdict(inspect(copy), len(copy)) == "No sign found"


def test_a_table_with_too_few_columns_gets_no_all_clear():
    rng = np.random.default_rng(3)
    table = pd.DataFrame({"age": rng.normal(50, 9, 500).round(1), "bmi": rng.normal(26, 4, 500).round(1)})
    assert verdict(inspect(table), len(table)) == "Not enough columns to tell"
