# CFB 26 Roster Scraping Tools

Utilities for capturing, stitching, renaming, and prompting AI transcription for EA Sports College Football 26 roster screenshots taken through Xbox Cloud Gaming.

This repository is intended for a manual-assisted workflow: the scripts automate screenshots and controller navigation, but the user still verifies screen position, crop bounds, and row selection.

## Contents

| File | Purpose |
| --- | --- |
| `find_crop.py` | Opens a crop-calibration UI and saves roster-table screenshot bounds. |
| `capture_and_stitch_team.py` | Captures full-team roster blocks across multiple column sections, stitches each block into one image, and checkpoints completed teams. |
| `bulk_rename_teams.py` | Renames numbered `team_###` folders and files to real team names. |
| `cfb_selective_row_capture.py` | Captures selected individual player rows by position group using hotkeys. |
| `cfb_prompts.ahk` | AutoHotkey v2 hotkeys that copy position-specific TSV transcription prompts to the clipboard. |

## Requirements

Python scripts require Windows and access to the active Xbox Cloud Gaming window.

Python packages:

```bash
pip install pyautogui pillow vgamepad keyboard
```

Additional requirements:

- AutoHotkey v2 for `cfb_prompts.ahk`.
- Xbox Cloud Gaming open in Chrome or Edge.
- A visible roster table at a stable browser zoom/window size.
- A virtual Xbox controller driver compatible with `vgamepad`.

## Suggested workflow

1. **Calibrate the crop**
   ```bash
   python find_crop.py
   ```
   Focus the Xbox/Chrome/Edge window, wait for the screenshot, then drag around the exact roster table. Copy the printed `ROSTER_LEFT`, `ROSTER_TOP`, `ROSTER_WIDTH`, and `ROSTER_HEIGHT` values into `capture_and_stitch_team.py`.

2. **Capture and stitch team blocks**
   ```bash
   python capture_and_stitch_team.py
   ```
   Configure `START_TEAM_NUMBER`, `NUM_TEAMS_TO_CAPTURE`, and timing constants before running. The script captures four horizontal roster sections per block, stitches them into one image, deletes the temporary raw screenshots after a successful stitch, and writes `last_completed_team.txt` after each completed team.

3. **Rename team folders**
   ```bash
   python bulk_rename_teams.py
   ```
   This renames numbered team folders such as `team_001` to team names such as `Air Force` in both `raw_screenshots` and `stitched_blocks`.

4. **Capture selected rows when needed**
   ```bash
   python cfb_selective_row_capture.py
   ```
   Choose a position mode, set row bounds with `F2/F3/F4`, then capture the highlighted player row with `F8`. Press `Esc` to quit.
   These are scrapeable using the AutoHotkey/AI method.

5. **Copy transcription prompts**
   Run `cfb_prompts.ahk` with AutoHotkey v2 and use the configured hotkeys:

   | Hotkey | Prompt |
   | --- | --- |
   | `F9` | QB |
   | `F10` | HB |
   | `F11` | WR |
   | `F12` | TE |
   | `Ctrl+F9` | EDGE |
   | `Ctrl+F10` | MIKE |
   | `Ctrl+F11` | DB / CB / FS / SS |

   These hotkeys copy scripts to your clipboard that can be pasted to an AI to accurately transcribe the selective row files.

## Output folders and files

Generated files are intentionally not committed:

- `raw_screenshots/`
- `stitched_blocks/`
- `captures/`
- `bounds.json`
- `last_completed_team.txt`
- `crop_calibration_full.png`
- `crop_calibration_preview.png`
- `crop_calibration_marked.png`
- `crop_settings.txt`

## Calibration notes

The navigation constants are tuned values, not universal defaults. Recalibrate when any of these change:

- Browser window size
- Browser zoom
- Display resolution or scaling
- Xbox Cloud Gaming latency
- Roster screen layout
- Starting highlighted row or column

## Safety and reliability notes

These scripts send controller input and keyboard hotkeys to the active window. Before running, make sure the intended Xbox Cloud Gaming window is focused and no other important app can receive the automated input.
