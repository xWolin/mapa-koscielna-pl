"""Przetwarza surowe dane Overpass (obiekty kultu + landuse=religious, PL) w kompaktowy data.js.

Pobranie surowych danych (przyklad):
  curl -s https://overpass-api.de/api/interpreter -A "church-map/1.0" --data-urlencode \
    'data=[out:json][timeout:300];area["ISO3166-1"="PL"]->.pl;
     nwr["amenity"="place_of_worship"]["religion"="christian"](area.pl);out center tags;' \
    -o pow_raw.json
  curl -s https://overpass-api.de/api/interpreter -A "church-map/1.0" --data-urlencode \
    'data=[out:json][timeout:300];area["ISO3166-1"="PL"]->.pl;
     nwr["landuse"="religious"](area.pl);out center tags;' -o landuse_raw.json
Potem: python process.py
"""
import json
from collections import Counter
from pathlib import Path

SRC = Path("pow_raw.json")
LANDUSE = Path("landuse_raw.json")
OUT_DATA = Path("data.js")
OUT_STATS = Path("stats.json")


def coords(el):
    if el.get("type") == "node":
        return el.get("lat"), el.get("lon")
    c = el.get("center") or {}
    return c.get("lat"), c.get("lon")


def load_elements(path):
    if not path.exists():
        return []
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return []
    return raw.get("elements", []) if isinstance(raw, dict) else []


def main():
    records, denom_counter, catholic, no_coords = [], Counter(), 0, 0
    for el in load_elements(SRC):
        if el.get("type") == "count":
            continue
        y, x = coords(el)
        if y is None or x is None:
            no_coords += 1
            continue
        tags = el.get("tags", {}) or {}
        denom = tags.get("denomination") or ""
        is_cat = "catholic" in denom.lower()
        catholic += is_cat
        denom_counter[denom or "(brak)"] += 1
        records.append({
            "y": round(float(y), 6), "x": round(float(x), 6),
            "n": tags.get("name") or tags.get("name:pl") or "",
            "d": denom, "c": tags.get("addr:city") or tags.get("addr:place") or "",
            "k": 1 if is_cat else 0, "t": el.get("type", "")[:1], "i": el.get("id"),
        })

    landuse = []
    for el in load_elements(LANDUSE):
        if el.get("type") == "count":
            continue
        y, x = coords(el)
        if y is None or x is None:
            continue
        tags = el.get("tags", {}) or {}
        landuse.append({"y": round(float(y), 6), "x": round(float(x), 6),
                        "n": tags.get("name") or "", "t": el.get("type", "")[:1], "i": el.get("id")})

    with OUT_DATA.open("w", encoding="utf-8") as f:
        f.write("window.CHURCH_DATA=")
        json.dump(records, f, ensure_ascii=False, separators=(",", ":"))
        f.write(";\nwindow.LANDUSE_DATA=")
        json.dump(landuse, f, ensure_ascii=False, separators=(",", ":"))
        f.write(";\n")

    stats = {"total": len(records), "catholic": catholic,
             "other_christian": len(records) - catholic, "landuse": len(landuse),
             "no_coords_skipped": no_coords, "top_denominations": denom_counter.most_common(12)}
    OUT_STATS.write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(stats, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
