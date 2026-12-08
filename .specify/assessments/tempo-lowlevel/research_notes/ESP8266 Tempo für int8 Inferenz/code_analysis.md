# Code-Analyse: wohin gehen die ~208 ms pro Zeichen? (eigene Prüfung im Repo, 2026-12-08)

Quelle: Repository UltraTiny, Branch `claude/assess-tempo-lowlevel` (Stand `main` cdf3f87). Firmware in
dieser Session mit PlatformIO 6.2.0 / espressif8266@4.2.1 gebaut (`pio run` in `firmware-nodemcu/`),
Disassembly mit `xtensa-lx106-elf-objdump`. Keine Board-Messung in dieser Session (kein Board angeschlossen).

## Modell (models/nodemcu.utny, Header)

- d_model 128, 4 Schichten, 4 Köpfe à 32, 1 KV-Kopf, d_ff 384, Vokabular 92, Kontext 104; 583.296 Parameter
  (`/info` im Board-Lauf `bench/results/nodemcu_allgemein_board_20261124.json`).
- int8-MACs pro Zeichen (eigene Rechnung): je Schicht wq 128·128 + wk 32·128 + wv 32·128 + wo 128·128
  + w1 384·128 + w2 128·384 = 139.264; × 4 = 557.056; Kopf (geteilt mit tok_emb) 92·128 = 11.776 →
  **≈ 569.000 MACs und ≈ 569 KB Gewichtsbytes, die pro Zeichen einmal aus dem Flash gestreamt werden**
  (Flash-Cache 32 KB → praktisch jedes Gewichtsbyte ist ein Cache-Miss).

## Messdaten neu ausgewertet (confidence: high, cited)

Aus `bench/results/nodemcu_allgemein_board_20261124.json` (40 Fragen, Board, 160 MHz), lineare Regression
der ms/Zeichen über die mittlere Kontextposition der Antwort (Position ≈ Fragelänge + 2 + Antwortlänge/2):

- **ms/Zeichen ≈ 144 + 1,24 · Position** (r = 0,977).
- Zeit bis zum ersten Zeichen: **first_ms ≈ 140 + 1,23 · Fragelänge** (r = 0,996).
- Deutung: ein **fester Anteil ≈ 140–144 ms** (Matrix-Vektor-Produkte, Quantisierung, Normen, Kopf) und ein
  **positionsabhängiger Anteil ≈ 1,24 ms je Kontextposition** (Aufmerksamkeit: Scores, Softmax,
  Wertmischung). Bei Position 52: ≈ 64 ms; bei Position 104: ≈ 129 ms → am Kontextende ≈ 273 ms/Zeichen
  (≈ 3,7 Z/s). Die gemessenen Antworten lagen bei Position ~40–70.

## Aufmerksamkeit (runtime/src/forward.c) — Software-Gleitkomma skaliert mit der Position

Pro Schicht, Kopf und Kontextposition t:
- Score: int-Skalarprodukt (32 MACs) + 1 int→float + 3 float-Mul → 4 Float-Ops.
- Softmax: Vergleich, Subtraktion, `ut_expf` (floorf, ~10 Mul/Add, ldexpf), Summe, Division → ~20 Float-Ops.
- **Wertmischung** `acc += scores[t] * ((float)vq[t*hd+j] * vs[t])` für j = 0..31: je j 1 int→float,
  2 Mul, 1 Add → **128 Float-Ops je Kopf und Position**.
- Summe ≈ (4 + 20 + 128) · 4 Köpfe · 4 Schichten ≈ **2.430 Software-Float-Ops je Kontextposition**, davon
  ≈ 84 % Wertmischung.
- Abgleich mit der Messung: 1,24 ms = 198.000 Takte bei 160 MHz → **≈ 80 Takte je Software-Float-Op**
  (inkl. Aufruf, Laden). Das passt zur Größenordnung von Soft-Float auf einem Kern ohne FPU
  (ASSUMPTION bis zur Board-Messung, siehe cpu_compute.md).
- `__addsf3`, `__mulsf3`, `__floatsisf` liegen im **Masken-ROM** (0x4000xxxx, `nm firmware.elf`), d. h. sie
  laufen ohne Flash-Cache; `__divsf3` liegt im Flash (0x40213560).

## Fester Anteil (~144 ms) — grobe Aufteilung (ASSUMPTION, zu messen)

- **int8-MAC-Schleife** `ut_dot_i8` (Disassembly): 31 Befehle je 4 MACs (2× l32i, 8× slli/srai zur
  Vorzeichenerweiterung — der LX106-Build nutzt kein SEXT —, 4× mul16s, Adds, Schleife) ≈ 8 Befehle/MAC.
  Bei ~1 Takt/Befehl ohne Stalls: ≈ 4,6 Mio. Takte ≈ **29 ms**.
- Die Schleife liegt im **Flash (irom0, 0x402084a8)**, nicht im IRAM. Sie teilt sich den 32-KB-Cache mit den
  Gewichten, die gerade durchgestreamt werden → Code-Zeilen werden verdrängt und nachgeladen.
- Float außerhalb der Aufmerksamkeit (eigene Zählung): Quantisierung (Division je Element, floorf, Vergleiche)
  über ≈ 960 Elemente je Schicht, 832 Zeilen-Skalierungen, 2 RMSNorms, Residuen → ≈ 10.000 Float-Ops je
  Schicht, ≈ 41.000 je Zeichen → bei ~80 Takten ≈ **21 ms**.
- **Rest ≈ 90 ms → Flash-Wartezeit** für ≈ 569 KB: entspräche ≈ 6,3 MB/s effektiv.
- **Build-Einstellung**: `platformio.ini` setzt weder `board_build.flash_mode` noch `board_build.f_flash`;
  das Board-Profil `nodemcuv2.json` gibt **`flash_mode: dio`, `f_flash: 40000000`** vor. DIO bei 40 MHz =
  2 Bit/Takt = 10 MB/s Rohrate, abzüglich Befehls-/Adress-/Dummy-Takten je Cache-Zeile → 6,3 MB/s effektiv
  ist plausibel. QIO bei 80 MHz hätte die 4-fache Rohrate (siehe flash_cache.md zu Chip-Unterstützung).

## Budget-Lage im aktuellen Build

- IRAM (`.text` + `.text1`): 26.999 B von 32.768 B → **≈ 5,7 KB frei** für heiße Schleifen.
- DRAM: 77.388 B von 81.920 B belegt (inkl. 36-KB-Arena) — eine Tabelle oder Puffer im RAM geht nur aus der
  Arena-Reserve.
- Constitution II verlangt: Gewichte **in place aus dem Flash lesen, nicht ins RAM kopieren**; Float im
  Token-Pfad muss per Messung begründet sein. Constitution III: Rechenänderungen (z. B. Wertmischung in
  Ganzzahl) brauchen dieselbe Änderung in `reference.py` und neue Golden-Vektoren; reine Build-Einstellungen
  (Flash-Modus, Takt, IRAM-Platzierung) ändern die Rechnung nicht.

## Abgeleitete Hebel (Hypothesen, nicht gemessen)

| Hebel | betrifft | grobe Erwartung | Parität | Format |
|---|---|---|---|---|
| Flash 80 MHz (DIO) / QIO 80 MHz | ~90 ms Flash-Anteil | −40 bis −70 ms | unverändert | unverändert |
| Heiße Schleifen ins IRAM | Code-Cache-Misses | −5 bis −20 ms | unverändert | unverändert |
| Wertmischung/Softmax in Ganzzahl | 1,24 ms/Position | −50 bis −110 ms je nach Position | neue Referenz + Golden | unverändert |
| MAC-Schleife: 4 Zeilen je Durchlauf, Vorzeichenerweiterung sparen | ~29 ms | −10 bis −15 ms | bitgleich (Ganzzahl) | unverändert oder Layout-Bump |
| Quantisierung ohne Division je Element | Teil der ~21 ms | −5 bis −10 ms | neue Referenz | unverändert |
| Sub-Bit-Gewichte | Flash-Bytes | ? (Spec 011, FR-014) | neue Referenz | neues Format |
