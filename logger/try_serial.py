import csv
import serial

previous = None
previous_t = None
lines = 0
lost = 0
biggest = 0

port = serial.Serial("COM5", 921600)
with open("recording.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["count", "t_us", "led"])
    writer.writeheader()
    while True:
        line = port.readline()
        line = line.decode(errors="replace")
        line = line.strip()
        parts = line.split(",")
        try:
            n = int(parts[0])
            t = int(parts[1])
            led = int(parts[2])
            data = [
                {"count":n, "t_us":t, "led":led}
            ]
            writer.writerows(data)
            if previous is not None and previous_t is not None:
                if (n - previous) != 1:
                    print("jump", previous, n)
                    if (n - previous) > 1:
                        lost = lost + (n - previous - 1)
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



