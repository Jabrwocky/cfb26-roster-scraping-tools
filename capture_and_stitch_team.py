"""Capture and stitch full CFB 26 roster blocks by team.

This script drives Xbox Cloud Gaming with a virtual Xbox controller, captures
four horizontal roster sections for each roster block, stitches those captures
into one image, and moves through multiple teams. All navigation constants are
calibration values for the current display/browser/game layout.

When starting the script make sure to be on 'National' from the roster screen if you want team_001 to be Air Force,
and click the Xbox Cloud Gaming window. The script will LT+Down into the first captured team, so the initial position
should be one above the first team you want to capture.
"""

import os
import time
from pathlib import Path

import pyautogui
import vgamepad as vg
from PIL import Image, ImageOps


# =========================
# SETTINGS
# Adjust these values before each run. They describe where to start when it gets to a new row, how many
# teams/blocks to capture, and how long to wait between controller actions. There is also some optional cropping settings.
# =========================

START_TEAM_NUMBER = 1
NUM_TEAMS_TO_CAPTURE = 136
SETUP_FIRST_TEAM = True

BLOCKS_TO_CAPTURE = 8

RIGHT_PRESSES_EACH_SECTION = 15
HOLD_LEFT_SECONDS = 4.0
RIGHT_AFTER_RESET_PRESSES = 12
DOWN_PRESSES_NEXT_BLOCK = 10

START_ROW_DOWN_PRESSES = 5
START_RIGHT_PRESSES = 12

START_DELAY_SECONDS = 6

SCREENSHOT_DELAY = 0.6
BUTTON_WAIT = 0.38
BUTTON_HOLD = 0.16

POST_TEAM_SWITCH_SLEEP = 2.0
POST_LEFT_RESET_SLEEP = 1.0
POST_START_POSITION_SLEEP = 1.2
POST_BLOCK_SCROLL_SLEEP = 1.3
POST_SECTION_MOVE_SLEEP = 0.6

# These values are based on the find_crop.py utility and should be adjusted based on your own device and layout.
ROSTER_LEFT = 37
ROSTER_TOP = 550
ROSTER_WIDTH = 648
ROSTER_HEIGHT = 270


# =========================
# FOLDERS
# Files are written relative to this script so the project can be moved as one folder.
# =========================

BASE_DIR = Path(__file__).parent


# =========================
# CONTROLLER
# vgamepad exposes a virtual Xbox 360 controller that Xbox Cloud Gaming accepts.
# =========================

gamepad = vg.VX360Gamepad()


def press(button, hold=BUTTON_HOLD, wait=BUTTON_WAIT):
    """Press and release one virtual controller button with calibrated timing."""
    gamepad.press_button(button=button)
    gamepad.update()
    time.sleep(hold)

    gamepad.release_button(button=button)
    gamepad.update()
    time.sleep(wait)


def dpad_right(times):
    """Move the roster table right a fixed number of D-pad presses."""
    for _ in range(times):
        press(vg.XUSB_BUTTON.XUSB_GAMEPAD_DPAD_RIGHT)


def dpad_down(times):
    """Move the roster selection down a fixed number of D-pad presses."""
    for _ in range(times):
        press(vg.XUSB_BUTTON.XUSB_GAMEPAD_DPAD_DOWN)


def lt_down_one_team():
    """Advance one team using LT plus one D-pad down input."""
    # Holding LT changes the roster navigation context before the down press.
    gamepad.left_trigger_float(value_float=1.0)
    gamepad.update()

    time.sleep(0.3)

    press(
        vg.XUSB_BUTTON.XUSB_GAMEPAD_DPAD_DOWN,
        hold=0.25,
        wait=0.25
    )

    time.sleep(0.2)

    gamepad.left_trigger_float(value_float=0.0)
    gamepad.update()

    time.sleep(1.0)


def hold_left_fast(seconds):
    """Return the roster table to the left by holding two left inputs together."""
    # Combining D-pad left and stick left makes the horizontal reset faster.
    gamepad.press_button(button=vg.XUSB_BUTTON.XUSB_GAMEPAD_DPAD_LEFT)
    gamepad.left_joystick_float(x_value_float=-1.0, y_value_float=0.0)

    gamepad.update()
    time.sleep(seconds)

    gamepad.release_button(button=vg.XUSB_BUTTON.XUSB_GAMEPAD_DPAD_LEFT)
    gamepad.left_joystick_float(x_value_float=0.0, y_value_float=0.0)

    gamepad.update()
    time.sleep(0.3)


def setup_next_team_start_position():
    """Move to the next team and align the roster table at the configured start cell."""
    print("Switching to next team and setting start position...")

    lt_down_one_team()
    time.sleep(POST_TEAM_SWITCH_SLEEP)

    dpad_down(START_ROW_DOWN_PRESSES)
    time.sleep(0.25)

    dpad_right(START_RIGHT_PRESSES)
    time.sleep(POST_START_POSITION_SLEEP)


def screenshot(path):
    """Capture the configured roster-table region and save it to disk."""
    time.sleep(SCREENSHOT_DELAY)

    img = pyautogui.screenshot(
        region=(
            ROSTER_LEFT,
            ROSTER_TOP,
            ROSTER_WIDTH,
            ROSTER_HEIGHT
        )
    )

    img.save(path)
    print(f"Saved {path.name}")


# =========================
# CAPTURE
# =========================

def capture_block(team_name, raw_dir, block_num):
    """Capture all horizontal sections for one visible roster block."""
    photo_1 = raw_dir / f"{team_name}_block_{block_num:02d}_photo_1_RS_to_BCV.png"
    photo_2 = raw_dir / f"{team_name}_block_{block_num:02d}_photo_2_BTK_to_SAC.png"
    photo_3 = raw_dir / f"{team_name}_block_{block_num:02d}_photo_3_MAC_to_PRC.png"
    photo_4 = raw_dir / f"{team_name}_block_{block_num:02d}_photo_4_TAK_to_INJ.png"

    screenshot(photo_1)

    dpad_right(RIGHT_PRESSES_EACH_SECTION)
    time.sleep(POST_SECTION_MOVE_SLEEP)
    screenshot(photo_2)

    dpad_right(RIGHT_PRESSES_EACH_SECTION)
    time.sleep(POST_SECTION_MOVE_SLEEP)
    screenshot(photo_3)

    dpad_right(RIGHT_PRESSES_EACH_SECTION)
    time.sleep(POST_SECTION_MOVE_SLEEP)
    screenshot(photo_4)

    hold_left_fast(HOLD_LEFT_SECONDS)
    time.sleep(POST_LEFT_RESET_SLEEP)

    dpad_right(RIGHT_AFTER_RESET_PRESSES)
    time.sleep(POST_START_POSITION_SLEEP)

    return [photo_1, photo_2, photo_3, photo_4]


def scroll_to_next_block():
    """Move down to the next roster block after a stitched block is complete."""
    dpad_down(DOWN_PRESSES_NEXT_BLOCK)
    time.sleep(POST_BLOCK_SCROLL_SLEEP)


# =========================
# STITCHING
# =========================

def stitch_four(image_paths, output_path):
    """Horizontally stitch four roster-section screenshots into one image."""
    images = []

    for path in image_paths:
        img = Image.open(path).convert("RGB")
        img = ImageOps.exif_transpose(img)
        images.append(img)

    target_height = min(img.height for img in images)

    resized = []
    for img in images:
        new_width = int(img.width * target_height / img.height)
        resized.append(img.resize((new_width, target_height), Image.LANCZOS))

    total_width = sum(img.width for img in resized)
    stitched = Image.new("RGB", (total_width, target_height), "white")

    x = 0
    for img in resized:
        stitched.paste(img, (x, 0))
        x += img.width

    stitched.save(output_path, quality=95)
    print(f"Created stitched image: {output_path.name}")

    # Delete temporary raw captures for storage space only after the final stitched file exists.
    # This part can be commented out if you want to keep the raw screenshots for any reason.
    if output_path.exists():
        for path in image_paths:
            try:
                os.remove(path)
                print(f"Deleted raw screenshot: {path.name}")
            except Exception as e:
                print(f"Could not delete {path}: {e}")


# =========================
# CHECKPOINT
# =========================

def write_checkpoint(team_number):
    """Record the last completed team number for manual resume tracking."""
    checkpoint_path = BASE_DIR / "last_completed_team.txt"
    checkpoint_path.write_text(str(team_number), encoding="utf-8")


# =========================
# TEAM CAPTURE
# =========================

def capture_team(team_number, setup_before_capture):
    """Capture and stitch every configured roster block for one team."""
    team_name = f"team_{team_number:03d}"

    raw_dir = BASE_DIR / "raw_screenshots" / team_name
    stitched_dir = BASE_DIR / "stitched_blocks" / team_name

    raw_dir.mkdir(parents=True, exist_ok=True)
    stitched_dir.mkdir(parents=True, exist_ok=True)

    print()
    print("==============================")
    print(f"Capturing {team_name}")
    print("==============================")

    if setup_before_capture:
        setup_next_team_start_position()

    for block_num in range(1, BLOCKS_TO_CAPTURE + 1):
        print()
        print(f"=== {team_name}: block {block_num}/{BLOCKS_TO_CAPTURE} ===")

        block_images = capture_block(team_name, raw_dir, block_num)

        stitched_path = stitched_dir / f"{team_name}_block_{block_num:02d}_stitched.jpg"
        stitch_four(block_images, stitched_path)

        if block_num < BLOCKS_TO_CAPTURE:
            scroll_to_next_block()

    write_checkpoint(team_number)

    print()
    print(f"Done with {team_name}")
    print(f"Raw screenshots: {raw_dir}")
    print(f"Stitched images: {stitched_dir}")


# =========================
# MAIN
# =========================

def main():
    """Run the multi-team capture workflow."""
    print()
    print("Before starting:")
    print("1. Start on the team before Air Force if you want team_001 to be Air Force.")
    print("2. SETUP_FIRST_TEAM is True, so the script will LT+Down into the first captured team.")
    print("3. Click the Xbox Cloud Gaming window.")
    print()
    print(f"Starting in {START_DELAY_SECONDS} seconds...")
    print()

    time.sleep(START_DELAY_SECONDS)

    for i in range(NUM_TEAMS_TO_CAPTURE):
        team_number = START_TEAM_NUMBER + i

        if i == 0:
            setup_before_capture = SETUP_FIRST_TEAM
        else:
            setup_before_capture = True

        capture_team(team_number, setup_before_capture)

    print()
    print("All requested teams captured.")
    print("\a")


if __name__ == "__main__":
    main()