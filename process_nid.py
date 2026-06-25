"""Warstwa 'nid' = zabytki sakralne z rejestru NID, zlokalizowane przez Wikidata (P3424 + wspolrzedne).
Liczy ile obiektow sakralnych jest w pelnym rejestrze NID (CSV, CP1250) -> raport pokrycia.

Pobranie danych:
  # pelny rejestr zabytkow nieruchomych NID (CC BY 4.0), CP1250, separator ';'
  curl -sL -A "koscielna-mapa/1.0" \
    "https://api.dane.gov.pl/resources/2001150,rejestr-zabytkow-nieruchomych-plik-csv/file" -o nid_raw.csv
  # Wikidata: obiekty sakralne w PL z numerem rejestru zabytkow (P3424) + wspolrzedne (CC0)
  curl -s -G https://query.wikidata.org/sparql -H 'Accept: text/csv' -H 'User-Agent: koscielna-mapa/1.0 (mail)' \
    --data-urlencode 'query=SELECT ?item ?itemLabel ?lat ?lon ?nid WHERE {
      ?item wdt:P17 wd:Q36 ; wdt:P3424 ?nid ; p:P625/psv:P625 [ wikibase:geoLatitude ?lat ; wikibase:geoLongitude ?lon ] .
      ?item wdt:P31/wdt:P279* ?t . VALUES ?t { wd:Q16970 wd:Q44613 wd:Q34627 wd:Q108325 }
      SERVICE wikibase:label { bd:serviceParam wikibase:language "pl,en". } }' -o nid_wd_raw.csv
Potem: python process_nid.py  (po gen_json.py / process_wd.py)  &&  MAP_PW=haslo node encrypt.js
"""
import csv
import json
import re
from pathlib import Path

SACRAL = re.compile(r"ko[sś]ci|cerkiew|cerkw|kaplic|klasztor|opactwo|zb[oó]r|synagog|bo[zż]nic|"
                    r"plebani|dzwonnic|katedr|bazylik|kolegiat|sanktuari|parafi|cmentarz",
                    re.IGNORECASE)

wd = {}
with open("nid_wd_raw.csv", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        qid = (r.get("item") or "").rsplit("/", 1)[-1]
        lat, lon = r.get("lat"), r.get("lon")
        if not qid or not lat or not lon:
            continue
        try:
            y, x = round(float(lat), 6), round(float(lon), 6)
        except (ValueError, TypeError):
            continue
        cur = wd.setdefault(qid, {"y": y, "x": x, "n": r.get("itemLabel") or "", "r": "", "q": qid})
        if not cur["r"] and r.get("nid"):
            cur["r"] = r["nid"]
nid_layer = list(wd.values())

total_sacral = 0
try:
    with open("nid_raw.csv", encoding="cp1250", newline="") as f:
        for row in csv.DictReader(f, delimiter=";"):
            if SACRAL.search((row.get("FUNKCJA") or "") + " " + (row.get("NAZWA") or "")):
                total_sacral += 1
except FileNotFoundError:
    total_sacral = -1

data_path = Path("data.json")
data = json.loads(data_path.read_text(encoding="utf-8"))
data["nid"] = nid_layer
data_path.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
print(f"nid_layer (Wikidata, ze wspolrzednymi)={len(nid_layer)}  /  sakralne w rejestrze NID={total_sacral}")
print(f"data.json bytes={data_path.stat().st_size}")
