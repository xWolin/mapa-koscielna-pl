# Źródła danych — co da się legalnie zdobyć (i czego nie)

Research wieloagentowy (2026-06-25), 29 zweryfikowanych źródeł. Najważniejszy wniosek:

> **Nie istnieje legalny, maszynowy rejestr „która działka należy do Kościoła”.**
> Dane dzielą się na: (A) obiekty sakralne ze współrzędnymi, (B) rejestr zabytków,
> (C) kataster działek (geometria, bez właściciela), (D) agregaty (hektary, kwoty).

## Warstwy już na mapie
- **Obiekty kultu (OSM, ODbL)** — ~23,1 tys. (kościoły/kaplice). *fundament*
- **Tereny `landuse=religious` (OSM)** — ~10,6 tys.
- **Klasztory + właściciel/operator (Wikidata, CC0)** — ~900 (P127/P137 tylko ~40).
- **Zabytki sakralne — rejestr NID** — ~14,7 tys. (CC BY 4.0 / NID): ~9,3 tys. dokładnych (Wikidata P3424) + ~5,4 tys. dogeokodowanych adresem przez geokoder GUGiK (UUG). **~86%** rejestru sakralnego (~17,2 tys.). Punkty z flagą precyzji (dokładny / „≈ środek miejscowości"); odsiano ~3 tys. duplikatów przestrzennie i ~2,5 tys. trafień w złą miejscowość (niezgodne województwo).
- **Działka na klik (ULDK/GUGiK)** — numer + obrys działki pod punktem (na żywo).
- **Wniosek FOIA do KOWR** — `wniosek-FOIA-KOWR.md` (gotowy do wysłania; jedyna legalna droga do wykazu realnych gruntów przekazanych Kościołowi).

## Warstwy do dołożenia (roadmap, najwięcej za najmniej)
1. **Wikidata pełne wzbogacenie** (CC0) — diecezja (P708), nr zabytku (P3424) dla ~14,5 tys. kościołów; join do OSM po tagu `wikidata`.
2. **Rejestr zabytków NID — dataset 1130** (CC BY 4.0, `dane.gov.pl/pl/dataset/1130`) — ~78,6 tys. wpisów; filtr funkcja=kościół/cerkiew/kaplica/klasztor/plebania. Brak współrzędnych w CSV → dołożyć przez join P3424↔Wikidata lub geokodowanie PRG.
3. **Geofabrik `poland-latest.osm.pbf`** — bulk OSM offline (zamiast Overpass) do powtarzalnego pipeline.
4. **Ewidencja zabytków NID — dataset 2627** (CC BY 4.0) — szerszy zbiór niż rejestr.

## Czego NIE da się legalnie zdobyć (uczciwe granice)
- **Wykaz działek przekazanych przez Komisję Majątkową** — brak publicznego rejestru per-działka. Sprawozdanie MSWiA (najbliższe wykazowi) jest offline (martwy link BIP). Online tylko agregaty: ~100 tys. ha roszczeń, ~65 tys. ha zwrócone, 490 nieruchomości zabudowanych.
- **Właściciel działki (EGiB)** — część podmiotowa katastru niejawna. ULDK da geometrię i TERYT, **nie** właściciela.
- **Pełna geometria rejestru zabytków hurtem (WFS)** — `INSPIRE_WFS_IMD` = 404; WFS-em tylko prestiżowe podzbiory (World Heritage, Pomniki Historii).

## Jedyna droga do realnych „gruntów Kościoła” poza tym: wniosek FOIA
Dane o gruntach rolnych przekazanych Kościołowi (art. 70a) są pozyskiwalne **wnioskiem o informację publiczną do KOWR** (tak NGO SOiSH uzyskało liczbę 76 244 ha). To procedura urzędowa, nie gotowy plik — ale w pełni legalna i konkretna.

## Źródła kontekstowe (agregaty/teksty, nie do mapy)
- Sejm API interpelacji: `api.sejm.gov.pl/sejm/term7/interpellations` (bez CAPTCHA).
- Wikipedia „Komisja majątkowa” (indeks tematu), OKO.press (76 tys. ha), Polityka/Łazarewicz (konkretne sprawy: Białołęka 64 ha, Fiszewo 645 ha PGR, Drohiczyn 165 ha), monografia Walencika (analiza ilościowa), GUS „Wyznania religijne” (agregaty woj./diecezja).

*Licencje warstw: OSM = ODbL (atrybucja + share-alike przy redystrybucji bazy); Wikidata = CC0; NID = CC BY 4.0; ULDK/GUGiK = dane otwarte.*
