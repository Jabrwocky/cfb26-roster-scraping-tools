"""Interactive crop calibration for the CFB 26 roster table.

The script takes a screenshot from testing the capture_and_stitch_team.py script, displays it in a small Tkinter UI,
and lets the user drag a rectangle around the roster table. The user should drag the bounds to cover the roster heading
and all visible player rows. The selected bounds are saved as copy/paste settings for the capture script.
"""

import time
from pathlib import Path
import tkinter as tk

import pyautogui
from PIL import Image, ImageTk, ImageDraw


# Delay gives the user time to focus the browser/Xbox Cloud Gaming window.
START_DELAY_SECONDS = 6
OUTPUT_SCREENSHOT = Path("crop_calibration_full.png")
OUTPUT_PREVIEW = Path("crop_calibration_preview.png")
OUTPUT_SETTINGS = Path("crop_settings.txt")


def take_screenshot():
    """Capture the full screen after a short focus delay."""
    print()
    print(f"Click/focus the Xbox/Chrome/Edge window now.")
    print(f"Taking screenshot in {START_DELAY_SECONDS} seconds...")
    time.sleep(START_DELAY_SECONDS)

    img = pyautogui.screenshot()
    img.save(OUTPUT_SCREENSHOT)
    print(f"Saved full screenshot: {OUTPUT_SCREENSHOT}")
    return img


class CropSelector:
    """Tkinter canvas used to select and save roster-table crop bounds."""
    def __init__(self, root, image):
        """Initialize the full-screen image preview and mouse bindings."""
        self.root = root
        self.original = image.convert("RGB")
        self.img_width, self.img_height = self.original.size

        self.start_x = None
        self.start_y = None
        self.rect = None

        self.tk_img = ImageTk.PhotoImage(self.original)

        self.canvas = tk.Canvas(
            root,
            width=self.img_width,
            height=self.img_height,
            cursor="crosshair"
        )
        self.canvas.pack()

        self.canvas.create_image(0, 0, anchor="nw", image=self.tk_img)

        self.info = tk.Label(
            root,
            text="Drag a rectangle around the roster table. Release mouse to save crop settings.",
            font=("Arial", 12)
        )
        self.info.pack(fill="x")

        self.canvas.bind("<ButtonPress-1>", self.on_press)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)

    def on_press(self, event):
        """Start a new crop rectangle at the mouse-down location."""
        self.start_x = event.x
        self.start_y = event.y

        if self.rect:
            self.canvas.delete(self.rect)

        self.rect = self.canvas.create_rectangle(
            self.start_x,
            self.start_y,
            self.start_x,
            self.start_y,
            outline="red",
            width=3
        )

    def on_drag(self, event):
        """Resize the rectangle while the mouse is dragged."""
        cur_x = max(0, min(event.x, self.img_width))
        cur_y = max(0, min(event.y, self.img_height))

        self.canvas.coords(
            self.rect,
            self.start_x,
            self.start_y,
            cur_x,
            cur_y
        )

        left = min(self.start_x, cur_x)
        top = min(self.start_y, cur_y)
        right = max(self.start_x, cur_x)
        bottom = max(self.start_y, cur_y)

        width = right - left
        height = bottom - top

        self.info.config(
            text=f"LEFT={left} TOP={top} WIDTH={width} HEIGHT={height}"
        )

    def on_release(self, event):
        """Validate the crop, save previews, and write capture settings."""
        end_x = max(0, min(event.x, self.img_width))
        end_y = max(0, min(event.y, self.img_height))

        left = min(self.start_x, end_x)
        top = min(self.start_y, end_y)
        right = max(self.start_x, end_x)
        bottom = max(self.start_y, end_y)

        width = right - left
        height = bottom - top

        if width <= 0 or height <= 0:
            self.info.config(text="Invalid crop. Drag again.")
            return

        crop = self.original.crop((left, top, right, bottom))
        crop.save(OUTPUT_PREVIEW)

        preview = self.original.copy()
        draw = ImageDraw.Draw(preview)
        draw.rectangle((left, top, right, bottom), outline="red", width=5)
        preview.save("crop_calibration_marked.png")

        settings_text = f"""ROSTER_LEFT = {left}
ROSTER_TOP = {top}
ROSTER_WIDTH = {width}
ROSTER_HEIGHT = {height}
"""

        OUTPUT_SETTINGS.write_text(settings_text, encoding="utf-8")

        print()
        print("Paste these into your main script:")
        print(settings_text)
        print(f"Saved cropped preview: {OUTPUT_PREVIEW}")
        print(f"Saved marked screenshot: crop_calibration_marked.png")
        print(f"Saved settings: {OUTPUT_SETTINGS}")

        self.info.config(text="Saved. You can close this window.")
        self.root.after(1000, self.root.destroy)


def main():
    """Run the crop-calibration workflow."""
    img = take_screenshot()

    root = tk.Tk()
    root.title("Roster Crop Selector")
    selector = CropSelector(root, img)
    root.mainloop()


if __name__ == "__main__":
    main()