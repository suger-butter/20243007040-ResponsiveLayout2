"""Check the running Android UI on a disposable phone or tablet emulator."""
import re
import subprocess
import sys
import time
from pathlib import Path
from xml.etree import ElementTree

PACKAGE = "edu.practical.responsive.practical2"
ACTIVITY = PACKAGE + "/edu.practical.responsive.MainActivity"
WORDS = ("word_this", "word_is", "word_my", "word_first")


def adb(*args):
    return subprocess.check_output(["adb", *args])


def read_views():
    adb("shell", "uiautomator", "dump", "/sdcard/practical2-ui.xml")
    xml = adb("exec-out", "cat", "/sdcard/practical2-ui.xml")
    views = {}
    for node in ElementTree.fromstring(xml).iter("node"):
        resource = node.get("resource-id", "")
        if resource.startswith(PACKAGE + ":id/"):
            name = resource.split("/")[-1]
            views[name] = tuple(map(int, re.findall(r"-?\d+", node.get("bounds"))))
    return views


def check_layout(v, device, previous_orientation):
    title, subtitle = v["lab_title"], v["layout_title"]
    words = [v[key] for key in WORDS]
    change, cancel = v["change"], v["cancel"]
    x1, y1, x2, y2 = v["main"]
    orientation = "landscape" if x2 - x1 > y2 - y1 else "portrait"
    assert orientation != previous_orientation, "Waiting for rotation"
    for key in (*WORDS, "lab_title", "layout_title", "application_label", "change", "cancel"):
        left, top, right, bottom = v[key]
        assert x1 <= left < right <= x2 and y1 <= top < bottom <= y2, key
    assert change[2] <= cancel[0] and change[1] == cancel[1], "Button row"
    if device == "tablet":
        assert title[2] <= subtitle[0] and title[1] == subtitle[1], "Tablet header"
        assert words[0][1] == words[1][1] and words[2][1] == words[3][1], "Grid rows"
        assert words[0][0] == words[2][0] and words[0][3] <= words[2][1], "Grid columns"
        assert words[1][2] <= v["application_label"][0], "Tablet panes"
    else:
        assert all(cell[1] == words[0][1] for cell in words), "Phone word strip"
        if orientation == "landscape":
            assert title[2] <= words[0][0] and subtitle[2] <= change[0], "Landscape columns"
        else:
            assert title[3] <= subtitle[1] and subtitle[3] <= words[0][1], "Portrait bands"
            assert words[0][3] <= v["application_label"][1] < change[1], "Portrait label"
    return orientation


def main(device):
    if device not in ("phone", "tablet"):
        raise ValueError("Use phone or tablet")
    evidence = Path("screenshots")
    evidence.mkdir(exist_ok=True)
    adb("shell", "wm", "dismiss-keyguard")
    adb("shell", "am", "start", "-W", "-n", ACTIVITY)
    previous = None
    try:
        for rotation in ("0", "1"):
            adb("shell", "wm", "user-rotation", "lock", rotation)
            deadline = time.monotonic() + 60
            while True:
                try:
                    previous = check_layout(read_views(), device, previous)
                    break
                except (AssertionError, KeyError, ElementTree.ParseError, subprocess.CalledProcessError):
                    if time.monotonic() >= deadline:
                        raise
                    time.sleep(1)
            (evidence / f"{device}-{previous}.png").write_bytes(adb("exec-out", "screencap", "-p"))
            print(f"PASS: {device} {previous}", flush=True)
    finally:
        adb("shell", "wm", "user-rotation", "free")


if __name__ == "__main__":
    main(sys.argv[1])
