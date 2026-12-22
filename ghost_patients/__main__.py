"""python -m ghost_patients patients.csv [more.csv ...]"""

import sys

import pandas as pd

from .report import text_report


def main(paths: list[str]) -> int:
    if not paths:
        print(__doc__)
        return 2
    for path in paths:
        print(text_report(path, pd.read_csv(path, sep=None, engine="python")), end="\n\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
