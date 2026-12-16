# mini capture rig

Two IMUs and a phone camera on one clock: a small, home-built version of a wearable rig that records
people's hand movements as training data for robots.

![Pouring pasta: the phone video beside the IMU graphs, synced by the LED flash](docs/clip_pour.gif)

## What it is

- A FireBeetle 2 ESP32-E reads two MPU-6050 boards (GY-521) on one I²C bus, at addresses 0x68 and 0x69, 400 kHz.
- Every 5 ms (200 Hz, timed by the ESP32's microsecond clock) it sends one line of 15 numbers over USB at
  921,600 baud: sample count, time in µs, LED state, and accelerometer and gyro X, Y, Z of both boards.
- Once a second it wakes both boards again. A board that loses power for a moment comes back asleep and
  reads 0; without the wake it would stay asleep for the rest of the run.
- A Python logger saves each run as a CSV and counts lost samples.
- A phone films the hands from above. A red 5 mm LED on pin 2 flashes: a 2 s start mark, then 0.5 s every
  10 s. The flashes give the offset between the board's clock and the video's clock, found by code.
- The accelerometers are calibrated (offset and scale per axis), and a complementary filter turns
  accelerometer and gyro into angles.
- In the recording above, the board with the ESP32 and the LED (0x68, "head" in the CSV) is on the forearm,
  the other (0x69, "wrist") on the back of the hand, taped on two breadboards. The task: pouring pasta from
  one bowl into another, three times.

## Results: the pour recording of 16 Dec 2026

| | |
|---|---|
| Samples | 8,625 lines in 43.1 s, none lost |
| Rate | 200 Hz; 5,000–5,012 µs between samples |
| Boards | both awake for the whole run |
| Sync | video − board offset −4.0155 s, from the 2 s start flash, found by code |
| Drift | the next two flashes start within 2 ms of the predicted time, over 20 s: no drift within one frame (33 ms) |
| Accelerometer | calibrated: on the still holds of the calibration run, gravity reads 1.000 g (head) and 0.999–1.001 g (wrist); before, 0.952–1.100 g and 0.979–1.031 g |
| Angles | the hand's roll (sideways tilt) reaches about 45° in each pour, its pitch (forward tilt) swings between about +55° and −60°; at the end the filter says +2.4° roll and +1.3° pitch, next to the accelerometer's +2.6° and +1.4°; the gyro alone drifts to −18° and −47° |
| Video | phone, top view, 30 fps |

![Hand board roll and pitch during the three pours](docs/pour_angles.png)

First run, 11 Dec: 8,557 lines in 42.8 s, none lost; offset found by eye, ±1 frame; gyro offset within 5
counts of zero (0.04 °/s) on the table. Its whole-run plot: [docs/plot.png](docs/plot.png).

## How the sync works

There are two clocks: the board's starts at reset, the phone's when recording starts. The LED flash is the one
moment both of them see. The board writes `led = 1` with its own time; the video shows the first lit frame.

    board:   led 0 → 1 at t_us 10,750,503 (count 2001)          sync/board_flash.py
    video:   first lit frame at 6.735 s                         sync/find_flash.py
    offset:  6.735 − 10.751 = −4.0155 s

    check:   second flash, board 20.753 s → predicted 16.737 s → found at 16.735 s
             third flash,  board 30.755 s → predicted 26.739 s → the pixel count rises at 26.737 s

The offset is negative because the phone started about 4 s after the reset.

**Finding the LED in the video.** Each pixel is three numbers, blue, green and red, 0–255. White has all three
high; the LED's glow on the white breadboard reads about blue 105, green 92, red 255. So a pixel counts as LED
light when red > 240 and green < 150, and a picture counts as "LED on" when more than 17,999 pixels pass. In
this video:

| | pixels that pass |
|---|---|
| LED off, arm still (first 6.6 s) | 3,358–4,792 (bits of the red tape) |
| LED off, arm moving (the most) | 16,648 |
| the 2 s start flash | 21,027–24,376 |

The line sits between the last two. The rule is reliable with the arm still. While the arm moves, the red tape
and the angle of the LED change the count: it missed the third flash (11,907–14,198, the arm was turned), and a
lower line would fire on the tape during the pours. So only the start flash, taken with the arm at rest, sets the
offset; the later flashes only check it.

The first run (11 Dec) used the ESP32's own small LED. It was a few pixels in sunlight, so the flash was found
by eye with `sync/frame_viewer.py`: offset +7.129 s, ±1 frame.

## Angles

**Calibration.** A still board feels only gravity, so the length of its reading is 1 g at any lean. Each axis
has its own offset and scale; one hold cannot tell them apart, opposite faces can. Six numbers per board are
solved by least squares over the still holds of a 12-face calibration run (11 Dec).

![Accelerometer calibration: length of gravity before and after](docs/accel_calibration.png)

**The complementary filter.** The accelerometer gives the right angle on average but jumps with every push.
The gyro is smooth but gives speed, and adding it up drifts. The filter takes 98 % of (its own last angle +
the gyro's turn in this sample) and 2 % of the accelerometer's angle. The same filter runs twice: for roll
(the accelerometer's `atan2(y, z)` with gyro x) and for pitch (`atan2(−x, √(y² + z²))` with gyro y). In the pour
run the gyro alone drifts to −18° (roll) and −47° (pitch) by the end; the filter ends at +2.4° and +1.3°, next
to the accelerometer's +2.6° and +1.4°. With the arm resting at reset,
the gyro alone drifts about 2° in the first 8 s; on 11 Dec it drifted about 8° in the same time, probably
because its offset was taken while the arm moved.

**Foxglove.** `tools/to_mcap.py` writes a run and its video as one MCAP file: `/head/imu`, `/wrist/imu`
(calibrated) and `/camera`. Opened in app.foxglove.dev, the video and the graphs play on one timeline. The MCAP
files stay local (about 97 MB for the pour run).

![The pour run in Foxglove: the video and both accelerometers on one timeline, paused in pour 2](docs/foxglove.png)

## Folders

- `firmware/` — the steps, in order: `counter` (timing and the LED), `whoami`, `read_z`, `read_xyz`,
  `read_all`, `gyro_offset`, and `capture`, the one in use
- `logger/try_serial.py` — saves a run to `recordings/`, prints lost samples and the biggest gap
- `sync/find_flash.py` — goes through a video frame by frame and prints where the LED turns on
- `sync/board_flash.py` — prints where the LED turns on in a run's CSV
- `sync/frame_viewer.py` — steps through a video one frame at a time, with a zoom box
- `calib/` — the accelerometer calibration: the still holds, the solver, `calib.json`
- `angles/` — the complementary filter; `run.py` loads a run with the calibration applied
- `tools/clip.py` — the video beside the graphs, and a plot of the whole run
- `tools/to_mcap.py` — a run and its video as one MCAP file for Foxglove
- `data/` — the 11 Dec and 16 Dec runs, and the calibration holds
- `docs/` — the pictures in this file

## Run it

1. Upload `firmware/capture/capture.ino` (Arduino IDE, ESP32 core 3.3.12).
2. Boards still, press RST: the gyro offset is measured in the first moments.
3. Start the phone recording, then `python logger/try_serial.py` (port COM5). After 4 s it sends the start
   letter and the long flash begins. Ctrl+C stops the run.
4. The flash in the CSV: `python sync/board_flash.py`; in the video: `python sync/find_flash.py`. The offset is
   video time − board time.
5. `python tools/clip.py RUN.csv VIDEO OFFSET START LENGTH`
6. `python tools/to_mcap.py RUN.csv VIDEO OFFSET --calib calib/calib.json`, then open the `.mcap` in Foxglove.
7. Angles: `python comp_filter.py` from `angles/`.

Python 3.14 with pyserial, numpy, opencv-python, scipy, matplotlib, mcap and lz4.

## Who wrote what

Written by me: the ESP32 firmware, the clock sync, the accelerometer calibration and the filter. The Python
tools around them were written with Claude.

## Next

- A quaternion filter, for poses past upside down, where roll and pitch break
- The head board on the head, on longer wires, and a head camera, as in the real rig
- Printed holders instead of tape
- 60 fps video, for a sync step of 17 ms instead of 33
