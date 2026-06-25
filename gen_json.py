"""Buduje data.json {pow:[...],land:[...]} z surowych danych Overpass (wejscie do szyfrowania).

Pobranie surowych danych (przyklad):
  curl -s https://overpass-api.de/api/interpreter -A "church-map/1.0" --data-urlencode \
    'data=[out:json][timeout:300];area["ISO3166-1"="PL"]->.pl;
     nwr["amenity"="place_of_worship"]["religion"="christian"](area.pl);out center tags;' -o pow_raw.json
  curl -s https://overpass-api.de/api/interpreter -A "church-map/1.0" --data-urlencode \
    'data=[out:json][timeout:300];area["ISO3166-1"="PL"]->.pl;
     nwr["landuse"="religious"](area.pl);out center tags;' -o landuse_raw.json
Potem: python gen_json.py  &&  MAP_PW=twojehaslo node encrypt.js
"""
import json
from pathlib import Path


def coords(el):
    if el.get("type") == "node":
        return el.get("lat"), el.get("lon")
    c = el.get("center") or {}
    return c.get("lat"), c.get("lon")


def load(path):
    p = Path(path)
    if not p.exists():
        return []
    try:
        return json.loads(p.read_text(encoding="utf-8")).get("elements", [])
    except Exception:
        return []


pow_rows = []
for el in load("pow_raw.json"):
    if el.get("type") == "count":
        continue
    y, x = coords(el)
    if y is None or x is None:
        continue
    t = el.get("tags", {}) or {}
    denom = t.get("denomination") or ""
    pow_rows.append({
        "y": round(float(y), 6), "x": round(float(x), 6),
        "n": t.get("name") or t.get("name:pl") or "",
        "d": denom, "c": t.get("addr:city") or t.get("addr:place") or "",
        "k": 1 if "catholic" in denom.lower() else 0,
        "t": el.get("type", "")[:1], "i": el.get("id"),
    })

land_rows = []
for el in load("landuse_raw.json"):
    if el.get("type") == "count":
        continue
    y, x = coords(el)
    if y is None or x is None:
        continue
    t = el.get("tags", {}) or {}
    land_rows.append({"y": round(float(y), 6), "x": round(float(x), 6),
                      "n": t.get("name") or "", "t": el.get("type", "")[:1], "i": el.get("id")})

Path("data.json").write_text(
    json.dumps({"pow": pow_rows, "land": land_rows}, ensure_ascii=False, separators=(",", ":")),
    encoding="utf-8")
print(f"pow={len(pow_rows)} land={len(land_rows)} bytes={Path('data.json').stat().st_size}")
