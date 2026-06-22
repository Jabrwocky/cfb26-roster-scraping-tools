"""Capture selected CFB 26 roster rows by position group.

This helper is for targeted captures when a full stitched team image is not
needed. The user sets a row crop box with hotkeys, highlights one player in Xbox
Cloud Gaming, and presses F8 to capture each required horizontal segment.
"""

import json
import time
from pathlib import Path

import keyboard
import pyautogui
import vgamepad as vg


# ================= SETTINGS =================
# Output paths, position-specific segment counts, controller timing, and hotkeys.

OUTPUT_DIR = Path("captures")
BOUNDS_FILE = Path("bounds.json")

# Each position mode defines how many horizontal screenshots are needed and how
# far the script should move right between those screenshots. It also controls the file naming.
POSITION_CONFIGS = {
    "QB": {
        "segments": 2,
        "labels": ["A", "B"],
        "right_presses_between_segments": 15,
        "hold_left_seconds": 3.0,
        "right_after_reset_presses": 12,
    },
    "HB": {
        "segments": 3,
        "labels": ["A", "B", "C"],
        "right_presses_between_segments": 15,
        "hold_left_seconds": 3.0,
        "right_after_reset_presses": 12,
    },
    "WR": {
        "segments": 3,
        "labels": ["A", "B", "C"],
        "right_presses_between_segments": 15,
        "hold_left_seconds": 3.0,
        "right_after_reset_presses": 12,
    },
    "TE": {
        "segments": 3,
        "labels": ["A", "B", "C"],
        "right_presses_between_segments": 15,
        "hold_left_seconds": 3.0,
        "right_after_reset_presses": 12,
    },
    "EDGE": {
        "segments": 2,
        "labels": ["A", "B"],
        "right_presses_between_segments": 15,
        "hold_left_seconds": 3.0,
        "right_after_reset_presses": 12,
    },
    "MIKE": {
        "segments": 2,
        "labels": ["A", "B"],
        "right_presses_between_segments": 15,
        "hold_left_seconds": 3.0,
        "right_after_reset_presses": 12,
    },
    "CB": {
        "segments": 2,
        "labels": ["A", "B"],
        "right_presses_between_segments": 15,
        "hold_left_seconds": 3.0,
        "right_after_reset_presses": 12,
    },
    "FS": {
        "segments": 2,
        "labels": ["A", "B"],
        "right_presses_between_segments": 15,
        "hold_left_seconds": 3.0,
        "right_after_reset_presses": 12,
    },
    "SS": {
        "segments": 2,
        "labels": ["A", "B"],
        "right_presses_between_segments": 15,
        "hold_left_seconds": 3.0,
        "right_after_reset_presses": 12,
    },
}

SCREENSHOT_DELAY = 0.6
PRE_CAPTURE_DELAY = 3.0

BUTTON_HOLD = 0.16
BUTTON_WAIT = 0.38
POST_SECTION_MOVE_SLEEP = 0.6
POST_LEFT_RESET_SLEEP = 1.0
POST_START_POSITION_SLEEP = 1.2

START_BOUNDS_HOTKEY = "f2"
SET_TOP_LEFT_HOTKEY = "f3"
SET_BOTTOM_RIGHT_HOTKEY = "f4"
CAPTURE_PLAYER_HOTKEY = "f8"
QUIT_HOTKEY = "esc"


# ================= STATE =================
# Mutable session state. Bounds are loaded from bounds.json when available.

OUTPUT_DIR.mkdir(exist_ok=True)

bounds = None
top_left = None
setting_bounds = False
player_num = 1
position_mode = "QB"

gamepad = vg.VX360Gamepad()


# ================= CONTROLLER =================

def press(button, hold=BUTTON_HOLD, wait=BUTTON_WAIT):
    """Press and release one virtual controller button with calibrated timing."""
    gamepad.press_button(button=button)
    gamepad.update()
    time.sleep(hold)

    gamepad.release_button(button=button)
    gamepad.update()
    time.sleep(wait)


def dpad_right(times):
    """Move right across the roster columns by a fixed number of presses."""
    for _ in range(times):
        press(vg.XUSB_BUTTON.XUSB_GAMEPAD_DPAD_RIGHT)


def hold_left_fast(seconds):
    """Reset the roster table horizontally by holding left inputs."""
    gamepad.press_button(button=vg.XUSB_BUTTON.XUSB_GAMEPAD_DPAD_LEFT)
    gamepad.left_joystick_float(x_value_float=-1.0, y_value_float=0.0)
    gamepad.update()

    time.sleep(seconds)

    gamepad.release_button(button=vg.XUSB_BUTTON.XUSB_GAMEPAD_DPAD_LEFT)
    gamepad.left_joystick_float(x_value_float=0.0, y_value_float=0.0)
    gamepad.update()

    time.sleep(0.3)


# ================= HELPERS =================

def choose_position_mode():
    """Prompt for the position mode used to determine capture segments."""
    global position_mode

    available = list(POSITION_CONFIGS.keys())

    print("Available position modes:")
    for pos in available:
        print(f"- {pos}")

    choice = input("Position mode to capture [QB]: ").strip().upper()

    if not choice:
        choice = "QB"

    if choice not in POSITION_CONFIGS:
        print(f"Unknown position mode '{choice}'. Using QB.")
        choice = "QB"

    position_mode = choice
    print(f"Using position mode: {position_mode}")


def load_bounds():
    """Load the saved row-capture bounds from bounds.json, if present."""
    global bounds

    if BOUNDS_FILE.exists():
        data = json.loads(BOUNDS_FILE.read_text())
        bounds = (
            data["left"],
            data["top"],
            data["width"],
            data["height"],
        )
        print(f"Loaded saved bounds: {bounds}")


def save_bounds():
    """Persist the current row-capture bounds for future runs."""
    if bounds is None:
        return

    data = {
        "left": bounds[0],
        "top": bounds[1],
        "width": bounds[2],
        "height": bounds[3],
    }

    BOUNDS_FILE.write_text(json.dumps(data, indent=2))
    print("Saved bounds to bounds.json")


def countdown(seconds):
    """Print a short countdown before automated capture begins."""
    for i in range(int(seconds), 0, -1):
        print(f"Starting in {i}...")
        time.sleep(1)


def screenshot_row(filename):
    """Capture the configured row bounds and save the image."""
    time.sleep(SCREENSHOT_DELAY)

    img = pyautogui.screenshot(region=bounds)
    img.save(filename)
    print(f"Saved {filename}")


# ================= BOUNDS =================

def start_bounds():
    """Begin interactive row-bound selection using F3 and F4."""
    global setting_bounds, top_left

    setting_bounds = True
    top_left = None

    print()
    print("Bounds mode started.")
    print("Hover TOP-LEFT of highlighted row, then press F3.")
    print("Hover BOTTOM-RIGHT of highlighted row, then press F4.")


def set_top_left():
    """Save the current mouse position as the crop box top-left corner."""
    global top_left

    if not setting_bounds:
        print("Press F2 first.")
        return

    top_left = pyautogui.position()
    print(f"Top-left saved: {top_left}")


def set_bottom_right():
    """Save the current mouse position as the crop box bottom-right corner."""
    global bounds, setting_bounds

    if not setting_bounds:
        print("Press F2 first.")
        return

    if top_left is None:
        print("Press F3 first.")
        return

    x1, y1 = top_left
    x2, y2 = pyautogui.position()

    left = min(x1, x2)
    top = min(y1, y2)
    width = abs(x2 - x1)
    height = abs(y2 - y1)

    if width < 10 or height < 5:
        print("Bounds too small. Try again.")
        return

    bounds = (left, top, width, height)
    setting_bounds = False

    print(f"Bounds saved: {bounds}")
    save_bounds()
    print("Press F8 when Cloud Play is active and the player is highlighted.")


# ================= CAPTURE =================

def capture_player():
    """Capture all configured horizontal segments for the highlighted player."""
    global player_num

    if bounds is None:
        print("No bounds set. Press F2/F3/F4 first.")
        return

    config = POSITION_CONFIGS[position_mode]

    print()
    print(f"Prepare {position_mode} player {player_num:03d}.")
    print("Make sure Xbox Cloud Play is active and the correct row is highlighted.")
    countdown(PRE_CAPTURE_DELAY)

    print(f"Capturing {position_mode} player {player_num:03d}...")

    for i in range(config["segments"]):
        label = config["labels"][i]
        filename = OUTPUT_DIR / f"{position_mode}_player_{player_num:03d}_{label}.png"

        screenshot_row(filename)

        if i < config["segments"] - 1:
            dpad_right(config["right_presses_between_segments"])
            time.sleep(POST_SECTION_MOVE_SLEEP)

    print("Resetting left...")
    hold_left_fast(config["hold_left_seconds"])
    time.sleep(POST_LEFT_RESET_SLEEP)

    if config["right_after_reset_presses"] > 0:
        print("Moving right back to starting column...")
        dpad_right(config["right_after_reset_presses"])
        time.sleep(POST_START_POSITION_SLEEP)

    print(f"Done {position_mode} player {player_num:03d}.")
    player_num += 1
    print("Highlight next desired player, then press F8.")


# ================= RUN =================

def main():
    """Register hotkeys and keep the selective capture tool running."""
    choose_position_mode()
    load_bounds()

    print()
    print("CFB selective position row capture")
    print("----------------------------------")
    print("F2 = start bounds")
    print("F3 = save top-left")
    print("F4 = save bottom-right")
    print("F8 = capture highlighted player")
    print("ESC = quit")
    print()
    print(f"Current mode: {position_mode}")
    print()

    if bounds:
        print("Saved bounds loaded. Press F8 to use them, or F2 to redraw.")
    else:
        print("No bounds found. Press F2/F3/F4 to set them.")

    keyboard.add_hotkey(START_BOUNDS_HOTKEY, start_bounds)
    keyboard.add_hotkey(SET_TOP_LEFT_HOTKEY, set_top_left)
    keyboard.add_hotkey(SET_BOTTOM_RIGHT_HOTKEY, set_bottom_right)
    keyboard.add_hotkey(CAPTURE_PLAYER_HOTKEY, capture_player)

    keyboard.wait(QUIT_HOTKEY)
    print("Exiting.")


if __name__ == "__main__":
    main()