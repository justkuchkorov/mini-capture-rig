# Makes the result clip: the phone video on the left, live graphs of the IMU data on the right.
#
# Run it from the project folder:
#   python tools/clip.py RUN.csv VIDEO.mp4 OFFSET [START] [LENGTH]
#
#   RUN.csv    the file the logger saved
#   VIDEO.mp4  the phone video
#   OFFSET     seconds, from the LED flashes: video_time = t_us / 1e6 + OFFSET
#   START      where in the video to begin, in seconds (default 0)
#   LENGTH     how many seconds to make (default 30)
#
# It saves two files in recordings/:
#   clip_<video name>_<start>.mp4   the video beside the graphs
#   plot_<csv name>.png             the same graphs over the whole run

import sys
from pathlib import Path

import cv2
import numpy as np

RECORDINGS = Path(__file__).parent.parent / "recordings"
WINDOW = 4          # seconds shown in each graph
SIZE = 720          # height of the clip, and width and height of the graph panel

# BGR colours for x, y, z
COLORS = [(90, 90, 255), (100, 220, 100), (255, 170, 60)]
BACKGROUND = (30, 30, 30)
FONT = cv2.FONT_HERSHEY_SIMPLEX

# The 4 graphs: title, unit, csv column of x (y and z are the next two), raw counts per unit
GRAPHS = [
    ("head gyro", "deg/s", 6, 131),
    ("wrist gyro", "deg/s", 12, 131),
    ("head accel", "g", 3, 16384),
    ("wrist accel", "g", 9, 16384),
]


def load_run(path):
    # Reads the csv. Returns the times in seconds, and one table of x,y,z values per graph.
    table = np.loadtxt(path, delimiter=",", skiprows=1)
    times = table[:, 1] / 1e6
    values = []
    for title, unit, first, scale in GRAPHS:
        values.append(table[:, first:first + 3] / scale)
    return times, values


def find_ranges(times, values, t_start, t_end):
    # One y-range per graph: the 99th percentile of the data in this time span.
    # The graph goes from -range to +range, so it does not jump around.
    inside = (times >= t_start) & (times <= t_end)
    if inside.sum() < 10:
        inside = times >= 0
    ranges = []
    for graph in values:
        biggest = np.percentile(np.abs(graph[inside]), 99)
        ranges.append(max(biggest * 1.1, 0.01))
    return ranges


def number_text(value):
    # Short text for a number on the y axis.
    if value >= 10:
        return str(int(round(value)))
    return "%.2f" % value


def draw_graph(img, top, height, index, times, values, ymax, t_start, t_end, now):
    # Draws one graph into img. It shows the time from t_start to t_end.
    # If now is not None, a white line marks that time.
    title, unit, first, scale = GRAPHS[index]
    width = img.shape[1]
    left = 60
    right = width - 10
    plot_top = top + 24
    plot_bottom = top + height - 8
    if now is None:
        plot_bottom = top + height - 22     # room for the time numbers
    middle = (plot_top + plot_bottom) // 2
    half = (plot_bottom - plot_top) / 2

    # frame and zero line
    cv2.rectangle(img, (left, plot_top), (right, plot_bottom), (90, 90, 90), 1)
    cv2.line(img, (left, middle), (right, middle), (70, 70, 70), 1)

    # title and y-range
    cv2.putText(img, title + " (" + unit + ")", (left, top + 17), FONT, 0.5, (230, 230, 230), 1)
    cv2.putText(img, "+" + number_text(ymax), (4, plot_top + 10), FONT, 0.4, (180, 180, 180), 1)
    cv2.putText(img, "0", (40, middle + 4), FONT, 0.4, (180, 180, 180), 1)
    cv2.putText(img, "-" + number_text(ymax), (4, plot_bottom), FONT, 0.4, (180, 180, 180), 1)

    # legend
    for i, letter in enumerate("xyz"):
        cv2.putText(img, letter, (right - 70 + i * 22, top + 17), FONT, 0.5, COLORS[i], 2)

    # the three lines: only the samples inside the time span
    inside = (times >= t_start) & (times <= t_end)
    x_pixels = left + (times[inside] - t_start) / (t_end - t_start) * (right - left)
    for i in range(3):
        y_pixels = middle - values[index][inside, i] / ymax * half
        y_pixels = np.clip(y_pixels, plot_top, plot_bottom)
        points = np.column_stack([x_pixels, y_pixels]).astype(np.int32)
        if len(points) > 1:
            cv2.polylines(img, [points], False, COLORS[i], 1, cv2.LINE_AA)

    # the "now" line, or time numbers when it is the whole run
    if now is not None:
        x_now = int(left + (now - t_start) / (t_end - t_start) * (right - left))
        cv2.line(img, (x_now, plot_top), (x_now, plot_bottom), (255, 255, 255), 1)
    else:
        step = 5
        if t_end - t_start > 200:
            step = 20
        second = int(np.ceil(t_start / step) * step)
        while second <= t_end:
            x = int(left + (second - t_start) / (t_end - t_start) * (right - left))
            cv2.line(img, (x, plot_bottom), (x, plot_bottom + 4), (180, 180, 180), 1)
            cv2.putText(img, str(second), (x - 8, plot_bottom + 16), FONT, 0.4, (180, 180, 180), 1)
            second = second + step


def make_panel(width, height, times, values, ranges, t_start, t_end, now):
    # One picture with the 4 graphs stacked.
    panel = np.zeros((height, width, 3), np.uint8)
    panel[:] = BACKGROUND
    each = height // 4
    for index in range(4):
        draw_graph(panel, index * each, each, index, times, values, ranges[index], t_start, t_end, now)
    return panel


def save_plot(csv_path, times, values):
    # The 4 graphs over the whole run, saved as a png.
    ranges = find_ranges(times, values, times[0], times[-1])
    panel = make_panel(1200, 800, times, values, ranges, times[0], times[-1], None)
    path = RECORDINGS / ("plot_" + csv_path.stem + ".png")
    cv2.imwrite(str(path), panel)
    print("saved", path)


def make_clip(video_path, offset, start, length, times, values):
    # Goes through the video frame by frame and draws the graphs next to each one.
    video = cv2.VideoCapture(str(video_path))
    fps = video.get(cv2.CAP_PROP_FPS)
    frame_count = int(round(length * fps))
    video.set(cv2.CAP_PROP_POS_MSEC, start * 1000)

    # the imu time of a video time is video_time - offset
    ranges = find_ranges(times, values, start - offset, start + length - offset)

    out_path = RECORDINGS / ("clip_" + video_path.stem + "_" + format(start, "g") + ".mp4")
    writer = None
    written = 0
    for k in range(frame_count):
        ok, frame = video.read()
        if not ok:
            break
        # scale the frame to 720 px high
        new_width = int(round(frame.shape[1] * SIZE / frame.shape[0]))
        frame = cv2.resize(frame, (new_width, SIZE))
        # graphs: a window of 4 s that ends at this frame's time
        # (the frame's own time, the same clock find_flash.py uses for the offset)
        now = video.get(cv2.CAP_PROP_POS_MSEC) / 1000 - offset
        panel = make_panel(SIZE, SIZE, times, values, ranges, now - WINDOW, now, now)
        picture = np.hstack([frame, panel])
        if writer is None:
            fourcc = cv2.VideoWriter_fourcc(*"mp4v")
            writer = cv2.VideoWriter(str(out_path), fourcc, fps, (picture.shape[1], picture.shape[0]))
        writer.write(picture)
        written += 1
    if writer is not None:
        writer.release()
    video.release()
    print("saved", out_path, "-", written, "frames at", round(fps, 2), "fps")


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("usage: python tools/clip.py RUN.csv VIDEO.mp4 OFFSET [START] [LENGTH]")
        sys.exit()
    csv_path = Path(sys.argv[1])
    video_path = Path(sys.argv[2])
    offset = float(sys.argv[3])
    start = 0.0
    length = 30.0
    if len(sys.argv) > 4:
        start = float(sys.argv[4])
    if len(sys.argv) > 5:
        length = float(sys.argv[5])

    RECORDINGS.mkdir(parents=True, exist_ok=True)
    times, values = load_run(csv_path)
    save_plot(csv_path, times, values)
    make_clip(video_path, offset, start, length, times, values)
