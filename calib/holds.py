# Reads data/calib_holds.csv: the still holds of the 11 Dec calibration run.
# load_holds("head") returns a list of (X, Y, Z), the averaged raw counts of each hold.

import csv
from pathlib import Path

HOLDS_FILE = Path(__file__).parent.parent / "data" / "calib_holds.csv"


def load_holds(board):
    holds = []
    with open(HOLDS_FILE) as f:
        for row in csv.DictReader(f):
            if row["board"] == board:
                holds.append((float(row["X"]), float(row["Y"]), float(row["Z"])))
    return holds
