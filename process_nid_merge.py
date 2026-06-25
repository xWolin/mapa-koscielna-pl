"""Scala warstwe NID: dokladne punkty z Wikidaty (data.json['nid']) + zgeokodowane GUGiK (nid_geo.csv,
tylko woj_ok=1), odsiewajac duplikaty przestrzennie (geokod blisko dokladnego punktu = ten sam obiekt).
Pole 'p' = precyzja: exact (Wikidata) / address (geokod pelny adres) / town (geokod srodek miejscowosci)."""
import csv
import json
from pathlib import Path

GRID = 1000  # 0.001 stopnia ~ 111 m; okno +-1 komorka ~ +-200 m tolerancji dedupu


def gcell(y, x):
    return (round(y * GRID), round(x * GRID))


data = json.loads(Path("data.json").read_text(encoding="utf-8"))
wd = data.get("nid", [])           # Wikidata: {y,x,n,r,q}
for w in wd:
    w["p"] = "exact"

# siatka zajetych komorek wokol dokladnych punktow
occupied = set()
for w in wd:
    cy, cx = gcell(w["y"], w["x"])
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            occupied.add((cy + dy, cx + dx))

added = 0
dropped_dup = 0
with open("nid_geo.csv", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        if r.get("woj_ok") != "1":
            continue
        try:
            y, x = float(r["lat"]), float(r["lon"])
        except (ValueError, KeyError):
            continue
        if gcell(y, x) in occupied:
            dropped_dup += 1
            continue
        wd.append({"y": round(y, 6), "x": round(x, 6), "n": r.get("nazwa") or "",
                   "r": r.get("reg") or "", "p": "address" if r.get("prec") == "address" else "town"})
        added += 1

data["nid"] = wd
Path("data.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
exact = sum(1 for w in wd if w["p"] == "exact")
addr = sum(1 for w in wd if w["p"] == "address")
town = sum(1 for w in wd if w["p"] == "town")
print(f"NID razem={len(wd)} (exact/Wikidata={exact}, geokod-adres={addr}, geokod-miejscowosc={town})")
print(f"dodane z geokodu={added}, odsiane duplikaty={dropped_dup}")
print(f"data.json bytes={Path('data.json').stat().st_size}")
