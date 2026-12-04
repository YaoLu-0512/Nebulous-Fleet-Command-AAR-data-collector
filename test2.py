"""Extract match data from every AfterActionReport XML in a directory.

Edit the SETTINGS block below, then run the script (or press Run in your IDE).
"""
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

# ----------------------------- SETTINGS -----------------------------------
# Folder containing the XML reports. Use a raw string (r"...") on Windows.
REPORTS_DIR = r"D:\Steam\steamapps\common\Nebulous\Saves\SkirmishReports"

# Where to write the result.
OUTPUT_FILE = "matches.json"

# Filename pattern to match.
PATTERN = "*.xml"

# True = also search subfolders.
RECURSIVE = True
# --------------------------------------------------------------------------


def parse(path):
    """Return one match dict, or None if the file should be skipped."""
    root = ET.parse(path).getroot()
    if root.findtext("GameFinished") != "true":
        return None
    if root.findtext("LocalPlayerSpectator") == "true":
        return None
    winner = root.findtext("WinningTeam")
    if not winner:
        return None

    teams = {}
    for team in root.findall("./Teams/*"):
        tid = team.findtext("TeamID")
        players = []
        for p in team.findall("./Players/*"):
            rank = p.findtext("PlayerRank")
            players.append({
                "id": p.findtext("AccountId/Value"),
                "name": p.findtext("PlayerName"),
                "rank": int(rank) if rank is not None else None,
                "ships": [s.findtext("HullKey")
                          for s in p.findall("./Ships/ShipBattleReport")],
            })
        teams[tid] = players

    return {"time": root.findtext("Time"), "winner": winner, "teams": teams}


def main():
    directory = Path(REPORTS_DIR)
    # Relative names are placed next to this script; absolute paths are used as-is.
    output = Path(__file__).resolve().parent / OUTPUT_FILE

    if not directory.is_dir():
        sys.exit(f"Not a directory: {directory}\nEdit REPORTS_DIR at the top of the script.")

    files = sorted(directory.rglob(PATTERN) if RECURSIVE else directory.glob(PATTERN))
    if not files:
        sys.exit(f"No files matching {PATTERN} in {directory}")

    matches, seen = [], set()
    skipped = failed = dupes = 0

    for f in files:
        try:
            m = parse(f)
        except (ET.ParseError, ValueError, OSError) as e:
            print(f"  failed: {f.name}: {e}", file=sys.stderr)
            failed += 1
            continue
        if m is None:
            skipped += 1
            continue
        # The same game can be uploaded by several players: dedupe on
        # time (to the minute) + the set of players.
        key = (m["time"][:16],
               tuple(sorted(p["id"] for t in m["teams"].values() for p in t)))
        if key in seen:
            dupes += 1
            continue
        seen.add(key)
        matches.append(m)

    matches.sort(key=lambda m: m["time"])
    output.write_text(json.dumps(matches))

    print(f"files found:        {len(files)}")
    print(f"matches kept:       {len(matches)}")
    print(f"duplicates removed: {dupes}")
    print(f"skipped (unfinished/spectator): {skipped}")
    print(f"failed to parse:    {failed}")
    print(f"written to:         {output.resolve()}")


if __name__ == "__main__":
    main()