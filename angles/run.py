# Reads one logger run and applies the accelerometer calibration from calib/calib.json.
# load_run(board) returns three lists, one entry per sample:
#   times  - seconds from the first sample
#   accel  - (x, y, z) in g, calibrated
#   gyro   - (x, y, z) in deg/s (the offset was already removed on the board)

import csv
import json
from pathlib import Path

ROOT = Path(__file__).parent.parent
RUN_FILE = ROOT / "data" / "run_2026-12-16_09-29-52.csv"  # the pour run; the 11 Dec run is run_2026-12-11_21-30-17.csv
CALIB_FILE = ROOT / "calib" / "calib.json"
GYRO_SCALE = 131  # raw counts per deg/s


def load_run(board):
    prefix = board[0]  # "h" or "w", as in the csv columns
    with open(CALIB_FILE) as f:
        calib = json.load(f)[board]
    offset, scale = calib["offset"], calib["scale"]

    times, accel, gyro = [], [], []
    with open(RUN_FILE) as f:
        for row in csv.DictReader(f):
            t = int(row["t_us"]) / 1e6
            if not times:
                start = t
            times.append(t - start)
            accel.append(tuple((float(row[prefix + "a" + k]) - offset[i]) / scale[i]
                               for i, k in enumerate("xyz")))
            gyro.append(tuple(float(row[prefix + "g" + k]) / GYRO_SCALE for k in "xyz"))
    return times, accel, gyro
