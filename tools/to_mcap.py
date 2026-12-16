# Turns one recorded run (IMU csv + phone video) into an MCAP file for Foxglove.
# Open the .mcap in app.foxglove.dev: the IMU graphs and the video share one timeline.
#
# Run it from the project folder:
#   python tools/to_mcap.py RUN.csv VIDEO.mov OFFSET [--calib calib.json]
#
#   RUN.csv    the file the logger saved
#   VIDEO.mov  the phone video
#   OFFSET     seconds, from the LED flashes: video_time = t_us / 1e6 + OFFSET
#   --calib    optional json: {"head": {"offset": [x,y,z], "scale": [x,y,z]}, "wrist": {...}}
#              accel in g = (raw - offset) / scale. Without it: offset 0, scale 16384.
#
# It saves recordings/<csv name>.mcap with three topics:
#   /head/imu, /wrist/imu   one message per csv row (accel in g, gyro in deg/s, count, led)
#   /camera                 foxglove.CompressedImage, 640 px wide jpeg, one per video frame
#
# Time: log time = start wall time from the csv file name (run_YYYY-MM-DD_HH-MM-SS)
# + (board time - board time of the first row). If the name has no date, it starts at 0.

import argparse
import base64
import json
import re
from datetime import datetime
from pathlib import Path

import cv2
import numpy as np
from mcap.writer import CompressionType, Writer

RECORDINGS = Path(__file__).parent.parent / "recordings"
JPEG_WIDTH = 640
JPEG_QUALITY = 70
GYRO_SCALE = 131        # raw counts per deg/s
ACCEL_SCALE = 16384     # raw counts per g

# name: (csv column of accel x, csv column of gyro x); y and z are the next two
BOARDS = {"head": (3, 6), "wrist": (9, 12)}

IMU_SCHEMA = {
    "type": "object",
    "properties": {
        "accel_x": {"type": "number"}, "accel_y": {"type": "number"}, "accel_z": {"type": "number"},
        "gyro_x": {"type": "number"}, "gyro_y": {"type": "number"}, "gyro_z": {"type": "number"},
        "count": {"type": "integer"},
        "led": {"type": "integer"},
    },
}

# The official Foxglove JSON schema of foxglove.CompressedImage
TIME_SCHEMA = {
    "type": "object",
    "title": "time",
    "properties": {
        "sec": {"type": "integer", "minimum": 0},
        "nsec": {"type": "integer", "minimum": 0, "maximum": 999999999},
    },
}
IMAGE_SCHEMA = {
    "title": "foxglove.CompressedImage",
    "description": "A compressed image",
    "type": "object",
    "properties": {
        "timestamp": TIME_SCHEMA,
        "frame_id": {"type": "string"},
        "data": {"type": "string", "contentEncoding": "base64"},
        "format": {"type": "string"},
    },
}


def load_run(path):
    # Reads the csv. Returns the whole table (one row per sample).
    return np.loadtxt(path, delimiter=",", skiprows=1)


def load_calib(path):
    # Reads the calibration json. Returns {} if there is no file.
    if path is None:
        return {}
    with open(path) as f:
        return json.load(f)


def calibrate_accel(raw, calib, board):
    # THE place for the accel calibration: (raw - offset) / scale, per axis.
    # raw is an array of rows with x,y,z counts. Returns g.
    offset = np.zeros(3)
    scale = np.full(3, float(ACCEL_SCALE))
    if board in calib:
        offset = np.array(calib[board]["offset"], dtype=float)
        scale = np.array(calib[board]["scale"], dtype=float)
    return (raw - offset) / scale


def start_wall_time(csv_path):
    # Seconds since 1970 of the run start, from the file name. 0 if the name has no date.
    # The name is the local time of the laptop, so it is read as local time.
    found = re.search(r"(\d{4}-\d{2}-\d{2})_(\d{2}-\d{2}-\d{2})", csv_path.name)
    if found is None:
        return 0.0
    text = found.group(1) + " " + found.group(2)
    return datetime.strptime(text, "%Y-%m-%d %H-%M-%S").timestamp()


def to_ns(wall_start, seconds_since_start):
    # Log time in nanoseconds.
    return int(round((wall_start + seconds_since_start) * 1e9))


def add_imu_messages(writer, table, calib, wall_start):
    # One message per csv row, for each board.
    times = (table[:, 1] - table[0, 1]) / 1e6
    schema_id = writer.register_schema("imu", "jsonschema", json.dumps(IMU_SCHEMA).encode())
    for board, (accel_col, gyro_col) in BOARDS.items():
        channel_id = writer.register_channel("/" + board + "/imu", "json", schema_id)
        accel = calibrate_accel(table[:, accel_col:accel_col + 3], calib, board)
        gyro = table[:, gyro_col:gyro_col + 3] / GYRO_SCALE
        for i in range(len(table)):
            message = {
                "accel_x": float(accel[i, 0]), "accel_y": float(accel[i, 1]), "accel_z": float(accel[i, 2]),
                "gyro_x": float(gyro[i, 0]), "gyro_y": float(gyro[i, 1]), "gyro_z": float(gyro[i, 2]),
                "count": int(table[i, 0]),
                "led": int(table[i, 2]),
            }
            log_time = to_ns(wall_start, times[i])
            writer.add_message(channel_id, log_time, json.dumps(message).encode(), log_time)


def make_image_message(frame, log_time):
    # Downscales one frame, makes a jpeg, wraps it as a foxglove.CompressedImage (json).
    height = int(round(frame.shape[0] * JPEG_WIDTH / frame.shape[1]))
    small = cv2.resize(frame, (JPEG_WIDTH, height), interpolation=cv2.INTER_AREA)
    ok, jpeg = cv2.imencode(".jpg", small, [cv2.IMWRITE_JPEG_QUALITY, JPEG_QUALITY])
    message = {
        "timestamp": {"sec": log_time // 1_000_000_000, "nsec": log_time % 1_000_000_000},
        "frame_id": "camera",
        "data": base64.b64encode(jpeg.tobytes()).decode("ascii"),
        "format": "jpeg",
    }
    return json.dumps(message).encode()


def add_camera_messages(writer, video_path, offset, board_start, board_end, wall_start):
    # Goes through the video. Frame time is read the same way as in clip.py.
    # Board time of a frame = video time - offset. Frames outside the csv are skipped.
    schema_id = writer.register_schema("foxglove.CompressedImage", "jsonschema",
                                       json.dumps(IMAGE_SCHEMA).encode())
    channel_id = writer.register_channel("/camera", "json", schema_id)
    video = cv2.VideoCapture(str(video_path))
    written = 0
    while video.grab():
        board_time = video.get(cv2.CAP_PROP_POS_MSEC) / 1000 - offset
        if board_time < board_start or board_time > board_end:
            continue
        ok, frame = video.retrieve()
        if not ok:
            break
        log_time = to_ns(wall_start, board_time - board_start)
        writer.add_message(channel_id, log_time, make_image_message(frame, log_time), log_time)
        written += 1
    video.release()
    return written


def convert(csv_path, video_path, offset, calib, out_path):
    table = load_run(csv_path)
    board_start = table[0, 1] / 1e6
    board_end = table[-1, 1] / 1e6
    wall_start = start_wall_time(csv_path)
    with open(out_path, "wb") as f:
        writer = Writer(f, compression=CompressionType.LZ4)
        writer.start()
        add_imu_messages(writer, table, calib, wall_start)
        frames = add_camera_messages(writer, video_path, offset, board_start, board_end, wall_start)
        writer.finish()
    print("saved", out_path, "-", len(table), "rows,", frames, "camera frames")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="IMU csv + video -> MCAP for Foxglove")
    parser.add_argument("csv")
    parser.add_argument("video")
    parser.add_argument("offset", type=float, help="video_time = board_time + offset, seconds")
    parser.add_argument("--calib", default=None, help="calibration json")
    args = parser.parse_args()

    RECORDINGS.mkdir(parents=True, exist_ok=True)
    csv_path = Path(args.csv)
    out_path = RECORDINGS / (csv_path.stem + ".mcap")
    convert(csv_path, Path(args.video), args.offset, load_calib(args.calib), out_path)
