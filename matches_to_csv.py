"""Load matches.json (from extract_matches.py), print a data summary and
export flat CSV tables for modelling.

Edit the SETTINGS block, then run the script. Output files are written to the
same folder as this script.
"""
import csv
import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

# ----------------------------- SETTINGS -----------------------------------
HERE = Path(__file__).resolve().parent
INPUT_FILE = HERE / "matches.json"
MATCHES_CSV = HERE / "matches_flat.csv"
PLAYERS_CSV = HERE / "player_stats.csv"
MIN_GAMES_FLAG = 10      # players below this are listed as "low data"
# --------------------------------------------------------------------------


def load_matches(path=INPUT_FILE):
    """Return a list of match dicts, sorted by time. Importable by other scripts."""
    with open(path, encoding="utf-8") as f:
        matches = json.load(f)
    matches.sort(key=lambda m: m["time"])
    return matches


def split_sides(match):
    """Return (side_a, side_b, a_won) or None if the match isn't two-sided.

    Sides are assigned by sorted team label, so 'TeamA' is always side A.
    """
    labels = sorted(match["teams"])
    if len(labels) != 2:
        return None
    a, b = labels
    return match["teams"][a], match["teams"][b], int(match["winner"] == a)


def mean_rank(players):
    ranks = [p["rank"] for p in players if p["rank"] is not None]
    return round(sum(ranks) / len(ranks), 3) if ranks else ""


def main():
    if not INPUT_FILE.exists():
        sys.exit(f"Not found: {INPUT_FILE}\nRun extract_matches.py first.")

    matches = load_matches()
    rows, bad = [], 0
    games, wins, ranks = Counter(), Counter(), defaultdict(list)
    names = {}  # latest known name per player id (matches are time-sorted)
    size_counts, a_wins = Counter(), 0

    for m in matches:
        sides = split_sides(m)
        if sides is None:
            bad += 1
            continue
        side_a, side_b, a_won = sides
        a_wins += a_won
        size_counts[f"{len(side_a)}v{len(side_b)}"] += 1

        for players, won in ((side_a, a_won), (side_b, 1 - a_won)):
            for p in players:
                games[p["id"]] += 1
                if p.get("name"):
                    names[p["id"]] = p["name"]
                wins[p["id"]] += won
                if p["rank"] is not None:
                    ranks[p["id"]].append(p["rank"])

        rows.append({
            "time": m["time"],
            "team_a_win": a_won,
            "size_a": len(side_a),
            "size_b": len(side_b),
            "mean_rank_a": mean_rank(side_a),
            "mean_rank_b": mean_rank(side_b),
            "team_a_ids": ";".join(p["id"] for p in side_a),
            "team_b_ids": ";".join(p["id"] for p in side_b),
            "team_a_names": ";".join(p.get("name") or "" for p in side_a),
            "team_b_names": ";".join(p.get("name") or "" for p in side_b),
        })

    # ---- CSV exports ----
    with open(MATCHES_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    with open(PLAYERS_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "name", "games", "wins", "win_rate", "mean_rank"])
        for pid, g in games.most_common():
            r = ranks[pid]
            w.writerow([pid, names.get(pid, ""), g, wins[pid], round(wins[pid] / g, 3),
                        round(sum(r) / len(r), 2) if r else ""])

    # ---- summary ----
    n = len(rows)
    counts = list(games.values())
    low = sum(1 for c in counts if c < MIN_GAMES_FLAG)
    print(f"matches:            {n}  (skipped, not two-sided: {bad})")
    print(f"time range:         {rows[0]['time'][:10]}  ->  {rows[-1]['time'][:10]}")
    print(f"team sizes:         {dict(size_counts)}")
    print(f"TeamA win rate:     {a_wins / n:.3f}   (far from 0.5 => side label matters)")
    print(f"distinct players:   {len(games)}")
    print(f"games per player:   min {min(counts)}, median {statistics.median(counts)}, "
          f"max {max(counts)}")
    print(f"players < {MIN_GAMES_FLAG} games:  {low}  ({low / len(games):.0%}) -> noisy ratings")
    print(f"\nwritten:\n  {MATCHES_CSV}\n  {PLAYERS_CSV}")


if __name__ == "__main__":
    main()