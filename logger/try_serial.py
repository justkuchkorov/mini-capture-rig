import csv
import time
from datetime import datetime
from pathlib import Path

import serial

previous = None
previous_t = None
lines = 0
lost = 0
biggest = 0
total = 0
total_lost = 0
start_sent = False

# the 15 columns of every line
columns = ["count", "t_us", "led",
           "hax", "hay", "haz", "hgx", "hgy", "hgz",
           "wax", "way", "waz", "wgx", "wgy", "wgz"]

port = serial.Serial("COM5", 921600)
# a new file for every run, named by the start time, in recordings/
name = datetime.now().strftime("run_%Y-%m-%d_%H-%M-%S.csv")
path = Path(__file__).parent.parent / "recordings" / name
path.parent.mkdir(parents=True, exist_ok=True)
opened = time.time()
print("saving to", path)
with open(path, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=columns)
    writer.writeheader()
    try:
        while True:
            # after 4 s (the board has finished calibrating) send one letter = the start flash
            if not start_sent and time.time() - opened > 4:
                port.write(b"s")
                start_sent = True
                print("start mark sent")
            line = port.readline()
            line = line.decode(errors="replace")
            line = line.strip()
            parts = line.split(",")
            try:
                if len(parts) != 15:
                    raise ValueError("not 15 values")
                values = [int(x) for x in parts]
                row = dict(zip(columns, values))
                n = row["count"]
                t = row["t_us"]
                writer.writerows([row])
                total += 1
                if previous is not None and previous_t is not None:
                    if (n - previous) != 1:
                        print("jump", previous, n)
                        if (n - previous) > 1:
                            lost = lost + (n - previous - 1)
                            total_lost = total_lost + (n - previous - 1)
                    lines += 1
                    biggest = max(biggest, t - previous_t)
                previous = n
                previous_t = t
            except (ValueError, IndexError):
                print("skip", parts)
                continue
            if lines == 200:
                print(lines, lost, biggest)
                lines = 0
                lost = 0
                biggest = 0
    except KeyboardInterrupt:
        print("stopped")
        print("saved", path)
        print("lines", total, "lost", total_lost)
