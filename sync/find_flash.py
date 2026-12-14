import sys
from pathlib import Path

import cv2

VIDEO = Path(__file__).parent.parent / "recordings" / "sync_test_1.mp4"


def led_on(frame):
    # YOURS - the rule.
    # frame is one picture: frame[row, column] gives [blue, green, red], each 0-255.
    # The picture is 848 x 848, so row and column go from 0 to 847.
    # Return True if the LED is on in this picture, False if not.
    raise NotImplementedError("your rule goes here")


def save_frame(seconds, name):
    # Saves the picture at this second of the video, so you can look at it.
    video = cv2.VideoCapture(str(VIDEO))
    video.set(cv2.CAP_PROP_POS_MSEC, seconds * 1000)
    ok, frame = video.read()
    path = VIDEO.parent / name
    cv2.imwrite(str(path), frame)
    print("saved", path)


def find_flashes():
    # Goes through the video picture by picture and asks led_on() about each one.
    # Prints the time of every picture where the LED goes from off to on.
    video = cv2.VideoCapture(str(VIDEO))
    was_on = False
    while True:
        ok, frame = video.read()
        if not ok:
            break
        t = video.get(cv2.CAP_PROP_POS_MSEC) / 1000
        on = led_on(frame)
        if on and not was_on:
            print("flash starts at", round(t, 3), "s")
        was_on = on


if __name__ == "__main__":
    # python find_flash.py            -> find the flashes
    # python find_flash.py 8.7 on.png -> save the picture at 8.7 s as on.png
    if len(sys.argv) == 3:
        save_frame(float(sys.argv[1]), sys.argv[2])
    else:
        find_flashes()
