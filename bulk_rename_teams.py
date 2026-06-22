"""Rename numbered CFB 26 capture folders to human-readable team names.

The capture workflow initially writes folders such as ``team_001`` and file names
that contain the same numbered team token. This script maps those folders to the
team list below and also replaces the numbered token inside each file name.
"""

from pathlib import Path

BASE_DIR = Path(__file__).parent

# Ordered to match the in-game team order used by the capture scripts.
TEAMS = [
    "Air Force", "Akron", "Alabama", "Appalachian State", "Arizona",
    "Arizona State", "Arkansas", "Arkansas State", "Army", "Auburn",
    "Ball State", "Baylor", "Boise State", "Boston College", "Bowling Green",
    "Buffalo", "BYU", "California", "Central Michigan", "Charlotte",
    "Cincinnati", "Clemson", "Coastal Carolina", "Colorado", "Colorado State",
    "Delaware", "Duke", "East Carolina", "Eastern Michigan", "Florida",
    "Florida Atlantic", "Florida International", "Florida State", "Fresno State",
    "Georgia", "Georgia Southern", "Georgia State", "Georgia Tech", "Hawaii",
    "Houston", "Illinois", "Indiana", "Iowa", "Iowa State",
    "Jacksonville State", "James Madison", "Kansas", "Kansas State",
    "Kennesaw State", "Kent State", "Kentucky", "Liberty", "Louisiana",
    "Louisiana Tech", "Louisville", "LSU", "Marshall", "Maryland",
    "Memphis", "Miami", "Miami (OH)", "Michigan", "Michigan State",
    "Mid Tenn State", "Minnesota", "Mississippi State", "Missouri",
    "Missouri State", "Navy", "NC State", "Nebraska", "Nevada",
    "New Mexico", "New Mexico State", "North Carolina", "North Texas",
    "Northern Illinois", "Northwestern", "Notre Dame", "Ohio", "Ohio State",
    "Oklahoma", "Oklahoma State", "Old Dominion", "Ole Miss", "Oregon",
    "Oregon State", "Penn State", "Pittsburgh", "Purdue", "Rice", "Rutgers",
    "Sam Houston State", "San Diego State", "San Jose State", "SMU",
    "South Alabama", "South Carolina", "Southern Miss", "Stanford",
    "Syracuse", "TCU", "Temple", "Tennessee", "Texas", "Texas A&M",
    "Texas State", "Texas Tech", "Toledo", "Troy", "Tulane", "Tulsa",
    "UAB", "UCF", "UCLA", "UCONN", "UL Monroe", "UMASS", "UNLV", "USC",
    "USF", "Utah", "Utah State", "UTEP", "UTSA", "Vanderbilt", "Virginia",
    "Virginia Tech", "Wake Forest", "Washington", "Washington State",
    "West Virginia", "Western Kentucky", "Western Michigan", "Wisconsin",
    "Wyoming",
]


def safe_name(name: str) -> str:
    """Return a Windows-safe folder/file name for a team name."""
    return (
        name.replace("/", "-")
        .replace("\\", "-")
        .replace(":", "-")
        .replace("*", "")
        .replace("?", "")
        .replace('"', "")
        .replace("<", "")
        .replace(">", "")
        .replace("|", "")
    )


def rename_folder_group(parent_folder: str) -> None:
    """Rename all numbered team folders inside one capture output directory."""
    parent = BASE_DIR / parent_folder

    for i, team in enumerate(TEAMS, start=1):
        old_name = f"team_{i:03d}"
        new_name = safe_name(team)

        old_folder = parent / old_name
        new_folder = parent / new_name

        if not old_folder.exists():
            print(f"Missing: {old_folder}")
            continue

        if new_folder.exists():
            print(f"Already exists, skipping: {new_folder}")
            continue

        # Rename files before the parent folder so file names match the final team folder.
        for path in list(old_folder.iterdir()):
            new_file_name = path.name.replace(old_name, new_name)
            path.rename(old_folder / new_file_name)

        old_folder.rename(new_folder)
        print(f"Renamed {old_name} -> {new_name}")


def main() -> None:
    """Rename the standard raw and stitched output folder groups."""
    rename_folder_group("raw_screenshots")
    rename_folder_group("stitched_blocks")


if __name__ == "__main__":
    main()
