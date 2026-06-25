# Mapa obiektów i terenów kościelnych w Polsce

Interaktywna, statyczna mapa (Leaflet) + tabela obiektów kultu i terenów religijnych w Polsce,
zbudowana z **otwartych danych OpenStreetMap**.

👉 **Live:** zobacz GitHub Pages tego repo.

## Co to jest

- **~23 100** chrześcijańskich obiektów kultu (kościoły, kaplice) — w tym **~20 300 katolickich**.
- **~10 600** terenów `landuse=religious` (działki/tereny przykościelne) jako osobna warstwa.
- Widok **mapy** (z klastrowaniem) ↔ **tabeli**, filtry po wyznaniu i wyszukiwarka po nazwie/miejscowości,
  linki do obiektu w OSM.

Dane wpieczone do repo (`data.js`) — strona jest w pełni statyczna, działa na GitHub Pages bez backendu
i bez odpytywania API z przeglądarki.

## Czego to NIE jest (ważne)

To **nie** jest kataster własności ani rejestr „wszystkich gruntów będących własnością Kościoła”.

Taki kompletny zbiór **nie istnieje jako dane otwarte**: własność nieruchomości jest w księgach
wieczystych (per-działka, bez pobierania hurtem) i w ewidencji gruntów (EGiB), gdzie dane właściciela
nie są jawne publicznie. Ta mapa pokazuje **obiekty i tereny kultu zmapowane w OSM** — bardzo dobry,
niemal kompletny obraz *kościołów*, ale nie obejmie gruntów rolnych, plebanii bez tagów czy
nieruchomości diecezjalnych.

### Jak (legalnie) zwiększyć pokrycie
- **Rejestry parafii** (publiczne wykazy diecezji) → geokodowanie → dodatkowa warstwa.
- **Komisja Majątkowa (1989–2011)** — opublikowane raporty/zestawienia przekazanych nieruchomości
  (Sejm, NIK, dziennikarstwo śledcze) → warstwa z podaniem źródła.
- **Działki po identyfikatorze** — jeśli masz konkretne numery działek/KW (z legalnego źródła),
  geometrię można dociągnąć z **ULDK (geoportal)** i narysować realny obrys działki.

## Źródło danych i licencja

Dane © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors, na licencji **ODbL**.
Migawka pobrana 2026-06-25 przez Overpass API.

## Regeneracja danych

```bash
# 1. pobierz z Overpass (obiekty kultu + landuse=religious dla PL) -> pow_raw.json, landuse_raw.json
# 2. przetwórz do kompaktowego data.js:
python process.py
```

## Stack

Czysty statyczny HTML/CSS/JS + [Leaflet](https://leafletjs.com) i
[Leaflet.markercluster](https://github.com/Leaflet/Leaflet.markercluster) (zwendorowane w `vendor/`).
