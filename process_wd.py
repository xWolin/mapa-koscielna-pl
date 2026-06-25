"""Scala warstwe Wikidata (klasztory + obiekty z wlascicielem/operatorem) do data.json jako 'wd'.

Pobranie wd_raw.csv (Wikidata SPARQL, CC0 — wymaga realnego User-Agent z kontaktem):
  curl -s -G https://query.wikidata.org/sparql \
    --data-urlencode 'query=SELECT ?item ?itemLabel ?lat ?lon ?ownerLabel ?operatorLabel ?nid WHERE {
      ?item wdt:P17 wd:Q36 . ?item p:P625/psv:P625 [ wikibase:geoLatitude ?lat ; wikibase:geoLongitude ?lon ] .
      { ?item wdt:P31/wdt:P279* wd:Q44613 . }
      UNION { ?item wdt:P31/wdt:P279* wd:Q16970 . FILTER( EXISTS { ?item wdt:P127 [] } || EXISTS { ?item wdt:P137 [] } ) }
      OPTIONAL { ?item wdt:P127 ?owner . } OPTIONAL { ?item wdt:P137 ?operator . } OPTIONAL { ?item wdt:P3424 ?nid . }
      SERVICE wikibase:label { bd:serviceParam wikibase:language "pl,en". } }' \
    -H 'Accept: text/csv' -H 'User-Agent: koscielna-mapa/1.0 (twoj@email)' -o wd_raw.csv
Potem: python gen_json.py && python process_wd.py && MAP_PW=haslo node encrypt.js
"""
import csv
import json
from pathlib import Path

rows = {}
with open("wd_raw.csv", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        qid = (r["item"] or "").rsplit("/", 1)[-1]
        if not qid:
            continue
        try:
            y, x = round(float(r["lat"]), 6), round(float(r["lon"]), 6)
        except (ValueError, KeyError):
            continue
        cur = rows.setdefault(qid, {"y": y, "x": x, "n": r.get("itemLabel") or "",
                                    "o": "", "op": "", "r": "", "q": qid})
        if not cur["o"] and r.get("ownerLabel"):
            cur["o"] = r["ownerLabel"]
        if not cur["op"] and r.get("operatorLabel"):
            cur["op"] = r["operatorLabel"]
        if not cur["r"] and r.get("nid"):
            cur["r"] = r["nid"]

wd = list(rows.values())
with_owner = sum(1 for w in wd if w["o"] or w["op"])
data_path = Path("data.json")
data = json.loads(data_path.read_text(encoding="utf-8"))
data["wd"] = wd
data_path.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
print(f"wd={len(wd)} (z wlascicielem/operatorem={with_owner})  data.json bytes={data_path.stat().st_size}")
