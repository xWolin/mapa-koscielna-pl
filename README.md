# Mapa obiektów i terenów kościelnych w Polsce

Interaktywna, statyczna mapa (Leaflet) + tabela obiektów kultu i terenów religijnych w Polsce,
z **bramką hasła** i podglądem **działki ewidencyjnej po kliknięciu**.

👉 **Live:** GitHub Pages tego repo (wymaga hasła).

## Funkcje

- **Bramka hasła (szyfrowanie):** dane są **zaszyfrowane** (AES-256-GCM, klucz z hasła przez
  PBKDF2). Hasło jest *kluczem deszyfrującym*, nie zwykłym `if` — w repo leży tylko szyfrogram
  (`data.enc.json`). To realna ochrona także dla wrażliwszych warstw dodawanych później.
- **Mapa ↔ Tabela**, filtr po wyznaniu, wyszukiwarka po nazwie/miejscowości, linki do OSM.
- **Klik w punkt lub kościół → numer i obrys działki** (ULDK / geoportal GUGiK, na żywo).
  Logika: kościół stojący na działce zwykle jest jej właścicielem — ale to **poszlaka**,
  publiczny rejestr nie potwierdza własności.
- Warstwy: ~**23 100** obiektów kultu (~20 300 katolickich), ~**10 600** terenów
  `landuse=religious`, ~**900 klasztorów + właściciel/operator z Wikidata** (CC0),
  ~**14 700 zabytków sakralnych z rejestru NID** (~9,3 tys. dokładnych z Wikidata P3424
  + ~5,4 tys. dogeokodowanych adresem przez geokoder GUGiK; ~**86%** rejestru sakralnego).
  Punkty oznaczone precyzją: dokładny vs „≈ środek miejscowości".

Pełna analiza źródeł (co da się legalnie zdobyć, czego nie, roadmap kolejnych warstw):
[`ZRODLA-DANYCH.md`](ZRODLA-DANYCH.md). Gotowy wniosek o realne grunty Kościoła
(jedyna legalna droga): [`wniosek-FOIA-KOWR.md`](wniosek-FOIA-KOWR.md).

## Czego to NIE jest

To **nie** kataster własności ani rejestr „wszystkich gruntów Kościoła”. Taki kompletny zbiór
**nie istnieje jako dane otwarte**: własność jest w księgach wieczystych (per-działka, bez
pobierania hurtem) i w EGiB (dane właściciela niejawne publicznie). Mapa pokazuje obiekty/tereny
kultu z OSM + działkę *pod* obiektem z ULDK.

## Źródła i licencje

- Obiekty/tereny: © [OpenStreetMap](https://www.openstreetmap.org/copyright) (ODbL), migawka 2026-06-25.
- Działki (na klik): [ULDK / GUGiK](https://uldk.gugik.gov.pl) — krajowy serwis geoportalu.

## Regeneracja danych i zmiana hasła

```bash
# 1. pobierz surowe dane z Overpass (komendy w naglowku gen_json.py) -> pow_raw.json, landuse_raw.json
# 2. (opcjonalnie) pobierz Wikidata (komenda w naglowku process_wd.py) -> wd_raw.csv
# 3. zbuduj data.json:
python gen_json.py
python process_wd.py        # dokleja warstwe 'wd' (klasztory + wlasciciel) jesli jest wd_raw.csv
python process_nid.py       # warstwa 'nid' z Wikidata (dokladne) jesli sa nid_wd_raw.csv / nid_raw.csv
python geocode_nid.py       # (opcjonalnie, dlugie) geokoduje reszte rejestru NID przez GUGiK -> nid_geo.csv
python process_nid_merge.py # scala geokod do 'nid' (dedup przestrzenny, flaga precyzji)
# 4. zaszyfruj WLASNYM haslem (zmiana hasla = ten sam krok z innym MAP_PW):
MAP_PW="twoje-nowe-haslo" node encrypt.js   # -> data.enc.json
# 5. commit data.enc.json i push (GitHub Pages odswiezy sie samo)
```

Surowe `pow_raw.json` / `landuse_raw.json` / `data.json` są w `.gitignore` (duże, regenerowalne).

## Stack

Statyczny HTML/CSS/JS + [Leaflet](https://leafletjs.com) i
[Leaflet.markercluster](https://github.com/Leaflet/Leaflet.markercluster) (zwendorowane w `vendor/`).
Szyfrowanie: Web Crypto (przeglądarka) ⇄ Node `crypto` (`encrypt.js`).
