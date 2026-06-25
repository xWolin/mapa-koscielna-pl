"""Geokoduje sakralne rekordy rejestru NID przez oficjalny geokoder GUGiK (UUG).
Wznawialny: dopisuje do nid_geo.csv, pomija juz zrobione INSPIRE_ID.
Pelny adres -> punkt dokladny (type=address); sama miejscowosc -> srodek (type=city, przyblizone).
Weryfikuje wojewodztwo zwrocone przez GUGiK vs rejestr (flaga zgodnosci)."""
import csv
import json
import re
import ssl
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

SACRAL = re.compile(r"ko[sś]ci|cerkiew|cerkw|kaplic|klasztor|opactwo|zb[oó]r|synagog|bo[zż]nic|"
                    r"plebani|dzwonnic|katedr|bazylik|kolegiat|sanktuari|parafi", re.IGNORECASE)
OUT = Path("nid_geo.csv")
BASE = "https://services.gugik.gov.pl/uug/?request=GetAddress&srid=4326&location="

_ctx = ssl.create_default_context()  # weryfikacja TLS WLACZONA (systemowy/ certifi CA)


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "koscielna-mapa/1.0 (xwolin124@gmail.com)"})
    with urllib.request.urlopen(req, timeout=25, context=_ctx) as r:
        return json.loads(r.read().decode("utf-8"))


def geocode(q):
    data = fetch(BASE + urllib.parse.quote(q))
    res = data.get("results")
    if not res:
        return None
    first = res["1"] if isinstance(res, dict) else res[0]
    try:
        lat, lon = float(first["y"]), float(first["x"])
    except (ValueError, TypeError, KeyError):
        return None
    typ = data.get("type", "")
    woj = first.get("voivodeship") or ""
    if not woj:
        jed = first.get("jednostka") or ""  # "{Polska,woj,powiat,gmina}"
        parts = jed.strip("{}").split(",")
        woj = parts[1] if len(parts) > 1 else ""
    return lat, lon, typ, woj


def norm(s):
    return (s or "").strip().lower()


done = set()
if OUT.exists():
    with open(OUT, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            done.add(row["inspire"])

rows = []
with open("nid_raw.csv", encoding="cp1250", newline="") as f:
    for r in csv.DictReader(f, delimiter=";"):
        if SACRAL.search((r.get("FUNKCJA") or "") + " " + (r.get("NAZWA") or "")):
            rows.append(r)

new_file = not OUT.exists()
out = open(OUT, "a", encoding="utf-8", newline="")
w = csv.writer(out)
if new_file:
    w.writerow(["inspire", "nazwa", "funkcja", "woj", "miejscowosc", "reg", "lat", "lon", "prec", "woj_ok"])
    out.flush()

n = ok = miss = 0
for r in rows:
    insp = r.get("INSPIRE_ID") or ""
    if not insp or insp in done:
        continue
    miej = (r.get("MIEJSCOWOSC") or "").strip()
    if not miej:
        continue
    ul = (r.get("ULICA") or "").strip()
    nr = (r.get("NR_ADRESOWY") or "").strip()
    woj_exp = (r.get("WOJEWODZTWO") or "").strip()
    q = " ".join(x for x in [miej, ul, nr] if x)
    g = None
    try:
        g = geocode(q)
    except Exception:
        time.sleep(0.4)
    n += 1
    if g:
        lat, lon, typ, woj_got = g
        prec = "address" if typ == "address" else "town"
        woj_ok = "1" if norm(woj_got) == norm(woj_exp) else "0"
        w.writerow([insp, r.get("NAZWA", ""), r.get("FUNKCJA", ""), woj_exp, miej,
                    (r.get("WYKAZ_DOKUMENTOW") or "")[:40], round(lat, 6), round(lon, 6), prec, woj_ok])
        ok += 1
    else:
        miss += 1
    if n % 250 == 0:
        out.flush()
        print(f"{n} przetworzone | trafione={ok} | pudla={miss}", flush=True)
    time.sleep(0.05)

out.flush()
out.close()
print(f"GOTOWE: nowe={n} trafione={ok} pudla={miss} (plik {OUT})", flush=True)
sys.exit(0)
