import xml.etree.ElementTree as ET, glob, json

def parse(path: str) -> dict:
    r = ET.parse(path).getroot()
    if r.findtext("GameFinished") != "true" or r.findtext("LocalPlayerSpectator") == "true":
        return None
    teams = {}
    for t in r.findall("./Teams/*"):
        tid = t.findtext("TeamID")
        teams[tid] = [
            {"id": p.findtext("AccountId/Value"),
             "rank": int(p.findtext("PlayerRank")),
             "ships": [s.findtext("HullKey") for s in p.findall("./Ships/ShipBattleReport")]}
            for p in t.findall("./Players/*")
        ]
    return {"time": r.findtext("Time"), "winner": r.findtext("WinningTeam"),
            "teams": teams}

AARpath = r"D:\Steam\steamapps\common\Nebulous\Saves\SkirmishReports"
matches, seen = [], set()
for f in glob.glob(AARpath):
    m = parse(f)
    if not m: continue
    key = (m["time"][:16], tuple(sorted(p["id"] for t in m["teams"].values() for p in t)))
    if key in seen: continue
    seen.add(key); matches.append(m)

matches.sort(key=lambda m: m["time"])
print(matches[1]["time"])
json.dump(matches, open("matches.json", "w"))