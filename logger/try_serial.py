import serial

previous = None
previous_t = None

port = serial.Serial("COM5", 115200)
while True:
    line = port.readline()
    line = line.decode()
    line = line.strip()
    parts = line.split(",")
    try:
        n = int(parts[0])
        t = int(parts[1])
        if previous is not None and previous_t is not None:
            if (n - previous) != 1:
                print("jump", previous, n)
            print(t - previous_t)
        previous = n
        previous_t = t
    except (ValueError, IndexError):
        print("skip", parts)
        continue

