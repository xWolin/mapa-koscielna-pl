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
- ~**23 100** obiektów kultu (~20 300 katolickich) + ~**10 600** terenów `landuse=religious`.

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
# 2. zbuduj data.json:
python gen_json.py
# 3. zaszyfruj WLASNYM haslem (zmiana hasla = ten sam krok z innym MAP_PW):
MAP_PW="twoje-nowe-haslo" node encrypt.js   # -> data.enc.json
# 4. commit data.enc.json i push (GitHub Pages odswiezy sie samo)
```

Surowe `pow_raw.json` / `landuse_raw.json` / `data.json` są w `.gitignore` (duże, regenerowalne).

## Stack

Statyczny HTML/CSS/JS + [Leaflet](https://leafletjs.com) i
[Leaflet.markercluster](https://github.com/Leaflet/Leaflet.markercluster) (zwendorowane w `vendor/`).
Szyfrowanie: Web Crypto (przeglądarka) ⇄ Node `crypto` (`encrypt.js`).
