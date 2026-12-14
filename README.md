# mini capture rig

Two IMUs and a phone camera on one clock: a small, home-built version of a wearable rig that records
people's hand movements as training data for robots.

![The phone video beside the IMU graphs, synced by the LED flash](docs/clip.gif)

## What it is

- A FireBeetle 2 ESP32-E reads two MPU-6050 boards (GY-521) on one I²C bus, at addresses 0x68 and 0x69, 400 kHz.
- Every 5 ms (200 Hz, timed by the ESP32's microsecond clock) it sends one line of 15 numbers over USB at
  921,600 baud: sample count, time in µs, LED state, and accelerometer and gyro X, Y, Z of both boards.
- A Python logger saves each run as a CSV and counts lost samples.
- A phone films the hands from above. The ESP32 flashes an LED: a 2 s start mark, then 0.5 s every 10 s. The
  flashes give the offset between the board's clock and the video's clock.
- In the recording below, one board is on the hand (with the ESP32), the other on the forearm, taped on two
  breadboards.

## Results: the recording of 11 Dec 2026

| | |
|---|---|
| Samples | 8,557 lines in 42.8 s, none lost |
| Rate | 200 Hz; 5,000–5,010 µs between samples |
| Sync | video − board offset 7.129 s, ±1 frame (33 ms), from the 2 s start flash |
| Drift | three later flashes, over 22 s, start on the predicted frames: no drift within one frame |
| Gyro offset | 500 still readings at start-up, averaged and subtracted; lying still on the table, the gyro then averages within 5 counts of zero (0.04 °/s) |
| Accelerometer | not calibrated yet: gravity reads about 0.95 g on Z |

![The whole run: gyro and accelerometer of both boards](docs/plot.png)

## How the sync works

There are two clocks: the board's starts at reset, the phone's when recording starts. The LED flash is the one
moment both of them see. The board writes `led = 1` with its own time; the video shows the first lit frame.

    board:   led 0 → 1 at 8.439 s (count 1568)
    video:   first lit frame 467, at 15.568 s
    offset:  15.568 − 8.439 = 7.129 s

    check:   short flashes at board time 10.605, 20.606, 30.608 s
             → predicted at 17.734, 27.735, 37.737 s in the video → seen there

The long flash lasts 400 samples on the board and 60 frames in the video: 2.00 s on both clocks.

In this video the LED is a few pixels, in sunlight, on a moving hand, so the frames were found by eye with
`sync/frame_viewer.py`. An automatic flash finder needs a brighter LED facing the camera (see Next).

## Folders

- `firmware/` — the steps, in order: `counter` (timing and the LED), `whoami`, `read_z`, `read_xyz`,
  `read_all`, `gyro_offset`, and `capture`, the one in use
- `logger/try_serial.py` — saves a run to `recordings/`, prints lost samples and the biggest gap
- `sync/frame_viewer.py` — steps through a video one frame at a time, with a zoom box
- `sync/find_flash.py` — goes through a video frame by frame and prints where the LED turns on
- `tools/clip.py` — the video beside the graphs, and a plot of the whole run
- `data/` — the 11 Dec run
- `docs/` — the pictures in this file

## Run it

1. Upload `firmware/capture/capture.ino` (Arduino IDE, ESP32 core 3.3.12).
2. Boards still, press RST: the gyro offset is measured in the first moments.
3. Start the phone recording, then `python logger/try_serial.py` (port COM5). After 4 s it sends the start
   letter and the long flash begins. Ctrl+C stops the run.
4. Find the first lit frame: `python sync/frame_viewer.py VIDEO START`
5. `python tools/clip.py RUN.csv VIDEO OFFSET START LENGTH`

Python 3.14 with pyserial, numpy and opencv-python.

## Who wrote what

Written by me: the ESP32 firmware (reading both MPU-6050s, the 200 Hz timing, the LED marks), the gyro offset,
and the clock sync. The Python tools around them (the logger's file handling, the frame viewer, the clip maker)
were written with Claude.

## Next

- Accelerometer calibration (12 faces already recorded)
- A complementary filter: the angle of each board
- Wake the chips again once a second, so a power blink cannot leave one asleep
- A brighter red LED facing the camera, and an automatic flash finder
- The head board on the head, on a 1 m shielded cable
- 3D-printed mounts instead of tape
- The recording as an MCAP file, viewed in Foxglove
