# Shows a video one picture at a time, so you can find by eye the first picture where the LED is on.
#
# Run it from the project folder:
#   python sync/frame_viewer.py VIDEO START [LENGTH]
#
#   VIDEO   the phone video
#   START   the second to begin at
#   LENGTH  how many seconds to load (default 5)
#
# Keys:   d  next picture    a  previous picture    p  print frame and time here    q  quit
#         (the right and left arrows work too)
# Mouse:  click on the picture to choose where the zoom box looks.
#
# The time shown is the picture's own time, the same clock clip.py uses for the offset.

import sys
from pathlib import Path

import cv2
import numpy as np

SHOW_WIDTH = 960    # the whole picture is shown this wide
ZOOM_BOX = 120      # pixels of the real picture inside the zoom box
ZOOM = 4            # how much the zoom box is blown up
WINDOW = "frame viewer"


def load(path, start, length):
    # Reads the video from the beginning and keeps the pictures from START to START + LENGTH.
    # Reading from the beginning, not jumping, so the frame number is exact.
    # Each picture is kept as a jpg in memory: 5 s of 1920 x 1080, unpacked, would be about 1 GB.
    video = cv2.VideoCapture(str(path))
    pictures = []
    number = 0
    while True:
        ok, frame = video.read()
        if not ok:
            break
        t = video.get(cv2.CAP_PROP_POS_MSEC) / 1000
        if t > start + length:
            break
        if t >= start:
            ok, packed = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 98])
            pictures.append((number, t, packed))
        number += 1
    return pictures


def draw(picture, number, t, centre):
    # One screen: the whole picture on the left with the zoom box marked, the zoom box blown up on the right.
    height, width = picture.shape[:2]
    half = ZOOM_BOX // 2
    x = min(max(centre[0], half), width - half)
    y = min(max(centre[1], half), height - half)
    box = picture[y - half:y + half, x - half:x + half]
    zoomed = cv2.resize(box, None, fx=ZOOM, fy=ZOOM, interpolation=cv2.INTER_NEAREST)

    scale = SHOW_WIDTH / width
    small = cv2.resize(picture, (SHOW_WIDTH, int(height * scale)))
    cv2.rectangle(small, (int((x - half) * scale), int((y - half) * scale)),
                  (int((x + half) * scale), int((y + half) * scale)), (0, 255, 255), 1)

    side = max(small.shape[0], zoomed.shape[0])
    screen = np.zeros((side, small.shape[1] + zoomed.shape[1], 3), np.uint8)
    screen[:small.shape[0], :small.shape[1]] = small
    screen[:zoomed.shape[0], small.shape[1]:] = zoomed
    cv2.putText(screen, f"frame {number}   {t:.3f} s", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
    return screen, scale


def main():
    path = Path(sys.argv[1])
    start = float(sys.argv[2])
    length = float(sys.argv[3]) if len(sys.argv) > 3 else 5
    pictures = load(path, start, length)
    if not pictures:
        print("no pictures between", start, "and", start + length, "s")
        return
    print("loaded", len(pictures), "pictures")

    first = cv2.imdecode(pictures[0][2], cv2.IMREAD_COLOR)
    state = {"i": 0, "centre": (first.shape[1] // 2, first.shape[0] // 2), "scale": 1}

    def on_click(event, mx, my, flags, param):
        # a click on the left side moves the zoom box there
        if event == cv2.EVENT_LBUTTONDOWN and mx < SHOW_WIDTH:
            state["centre"] = (int(mx / state["scale"]), int(my / state["scale"]))

    cv2.namedWindow(WINDOW)
    cv2.setMouseCallback(WINDOW, on_click)
    while True:
        number, t, packed = pictures[state["i"]]
        screen, state["scale"] = draw(cv2.imdecode(packed, cv2.IMREAD_COLOR), number, t, state["centre"])
        cv2.imshow(WINDOW, screen)
        key = cv2.waitKeyEx(30)
        if key in (ord("d"), 2555904):
            state["i"] = min(state["i"] + 1, len(pictures) - 1)
        elif key in (ord("a"), 2424832):
            state["i"] = max(state["i"] - 1, 0)
        elif key == ord("p"):
            print("frame", number, "time", round(t, 3), "s")
        elif key == ord("q") or cv2.getWindowProperty(WINDOW, cv2.WND_PROP_VISIBLE) < 1:
            break
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
