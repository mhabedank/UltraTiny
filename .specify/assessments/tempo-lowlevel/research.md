# Idea Research: Mehr Tempo auf dem Board durch Low-Level-Optimierung

- **Slug**: tempo-lowlevel
- **Created**: 2026-12-08
- **Evidence confidence (overall)**: medium (Zeitaufteilung aus Board-Messdaten abgeleitet, nicht direkt
  gemessen; externe Zahlen zu ESP8266 dünn, viele nur aus Suchauszügen)

Grundlage: Deep-Research mit vier Rechercheuren (Flash/Cache, CPU/Soft-Float, Kernel-Formate, Vorarbeiten)
plus eigene Code-Prüfung. Notizen und Bericht liegen unter
[`research_notes/ESP8266 Tempo für int8 Inferenz/`](research_notes/) und
[`reports/ESP8266 Tempo für int8 Inferenz.md`](reports/). Die Firmware wurde in dieser Session mit
PlatformIO gebaut und disassembliert; ein Board war nicht angeschlossen.

## Users & Demand

- Der Projektinhaber will Korrektheit, Modellgröße und Tempo zugleich steigern; das Tempo (< 5 Z/s) sei der
  Engpass, der größere Modelle bremst — [source: intake.md] (confidence: high, cited)
- Das Tempo-Budget der Constitution (≥ 5 Z/s) ist heute gerissen: T2 4,8 Z/s, T3 3,8 Z/s im KPI-Bericht —
  [source: specs/ROADMAP.md Schritt 1, Spec 007] (high, cited)
- Spec 011 schätzt das Tempo neuer Kerne nur grob („10 × Software-Gleitkomma angenommen“) und hat noch keinen
  Board-Messwert — [source: bench/results/lab/report.md auf `claude/spec-011-kern-labor`] (high, cited)
- Wer das Board nutzt, erlebt heute ~0,2 s je Zeichen, gegen Ende des Kontexts ~0,27 s — [source: Regression
  unten] (medium, cited/abgeleitet)

## Prior Art

- **Intern, Spec 011 (PR #27, offen)**: FR-003/004 sehen ein Stufenprofil auf dem Board und die Aufteilung in
  Flash-Lesen / int8-MAC / Software-Float / Rest vor; FR-014 einen Kernel-Vergleich int8 / 2 Bit / ternär /
  LUT; FR-015 Sigmoid/tanh per Tabelle; FR-016 Flash-Zufallszugriffe. Ausdrücklich **außerhalb** von 011:
  Produkt-Kernel, Formatänderung, Firmware-Änderung („MUST NOT change the product firmware“, FR-002) —
  [source: specs/011-kern-labor/spec.md] (high, cited)
- **Intern, `subbit-gewichte` (kill)**: Reihenfolge „erst Zeit pro Zeichen aufteilen, dann Kernel-Vergleich“;
  ist der Flash-Anteil klein, entfällt der Tempo-Grund für Sub-Bit — [source: .specify/assessments/subbit-gewichte/decision.md] (high, cited)
- **Intern, `rekurrenter-kern` (go für Labor)**: ein rekurrenter Kern würde die Aufmerksamkeit (und damit den
  positionsabhängigen Zeitanteil) ganz ersetzen; Einbau erst Spec 012 nach Laborbericht — [source:
  .specify/assessments/rekurrenter-kern/decision.md] (high, cited)
- **Intern, Profiler vorhanden**: `ut_feed` misst je Stufe (embed, norm, qkv, attn, wo, ffn, head) mit
  `micros()`, `/stats` gibt das Profil aus; in `bench/results/` ist aber kein Board-Profil gespeichert —
  [source: runtime/src/forward.c, runtime/src/console.c] (high, cited)
- **Extern, ESP8266**: kein veröffentlichter Tempowert eines Sprachmodells auf dem ESP8266 gefunden; einziges
  Projekt (junhuanchen/espllm, ~1,8 M ternäre Parameter im Flash) nennt kein Tempo. TFLite Micro,
  EloquentTinyML, AIfES, NNoM: keine ms-Werte auf dem ESP8266 — [source: prior_art.md, github.com] (medium, cited)
- **Extern, ESP32-S3 (nicht übertragbar, SIMD + PSRAM)**: stories260K 19–30 tok/s; slvDev/esp32-ai misst
  Ausgabekopf Flash → PSRAM 1757 → 194 ms/Schritt (≈ 9×), also Flash-Lesen als dominanter Hebel; Inlining
  des int8-Kernels machte ihn langsamer (95 → 155 ms) — [source: prior_art.md, github.com] (medium, cited)
- **Extern, Kernel-Formate**: keine veröffentlichten Zyklenzahlen int8 vs. ternär vs. LUT auf einem Kern ohne
  SIMD (Cortex-M0, RV32IM, LX106). T-MAC/bitnet.cpp-Gewinne beruhen auf SIMD-Tabellenbefehlen und
  übertragen sich nicht. LX106 hat kein Popcount → Bitebenen-Kernel unattraktiv; Addieren/Subtrahieren-Kernel
  bleibt Kandidat — [source: kernel_formats.md] (medium, cited/inference)

## Market & Context

- Ohne Gegenmaßnahme bleibt T2 unter Budget; jedes größere Modell wird linear langsamer (mehr Gewichtsbytes je
  Zeichen) — [source: problem-Logik aus code_analysis.md] (high, inference)
- Der gemappte Modellbereich ist bei int8 zu 87 % belegt (601 von 672 KB). **Größere Modelle sind bei int8 vom
  Flash-Fenster begrenzt, nicht vom Tempo**; mehr Parameter gehen nur mit weniger Bits je Gewicht, und dann
  wird Tempo je Parameter wieder entscheidend — [source: subbit-gewichte/decision.md, Constitution
  Technical Constraints] (high, cited)
- Spec 011 entscheidet über den Kern von 012 u. a. nach geschätztem µs/Zeichen. Wird der heutige Transformer
  durch Build- und Kernel-Tricks 2× schneller, verschiebt sich dieser Vergleich (T0 bei 600K würde das
  Tempo-Budget erfüllen) — [ASSUMPTION aus den Zahlen unten] (medium)

## Data & Constraints

**Zeitaufteilung, aus Board-Daten abgeleitet** (Spec-007-Lauf `nodemcu_allgemein_board_20261124.json`,
40 Fragen; eigene Regression, siehe `code_analysis.md`):

- **ms/Zeichen ≈ 144 + 1,24 · Kontextposition** (r = 0,977); erstes Zeichen ≈ 140 + 1,23 · Fragelänge
  (r = 0,996) — (high, cited/abgeleitet)
- Positionsabhängiger Teil = Aufmerksamkeit, fast nur **Software-Float**: ~2.430 Float-Ops je Position
  (84 % davon Wertmischung `scores[t] * (vq * vs[t])`); 1,24 ms/Position ⇒ ≈ 80 Takte je Float-Op, passend zu
  libgcc-Schätzungen (`__mulsf3` ~45–70 Takte, `__divsf3` ~180–250, `sqrtf` ~300–500) und Linpack ~100
  Takte/Flop — [source: code_analysis.md, cpu_compute.md] (medium)
- Fester Teil ~144 ms, grob: **Flash-Wartezeit ~70–90 ms** (≈ 569 KB/Zeichen durch 32-KB-Cache, ~19.000
  Zeilenfüllungen à 32 B; Rechnung aus SPI-Takten: DIO 40 MHz ≈ 73 ms), **int8-MAC ~25–30 ms**
  (31 Befehle je 4 MACs im Disassembly), **Float außerhalb der Aufmerksamkeit ~20 ms** — [source:
  code_analysis.md, flash_cache.md] (low–medium, Schätzung; nicht gemessen)

**Build- und Plattformfakten** (high, cited — eigener Build + Quellen):

- Flash läuft heute im **Board-Standard DIO, 40 MHz** (`nodemcuv2.json`; `platformio.ini` setzt nichts).
  Rohrate DIO 40 = 10 MB/s; DIO 80 ≈ 2×, QIO 80 ≈ 4× (Moddable, Espressif; ein Forenwert 160 KB in 100 ms
  → 46 ms; eine andere Quelle nennt nur +14 % für Dual → Quad: widersprüchlich) — [source: flash_cache.md]
- QIO-Risiken: Arduino-Core lässt den QIO-Init-Hook leer; manche ESP-12E-Boards booten nur in DIO; GPIO9/10
  müssen frei sein. Reihenfolge laut Recherche: erst DIO 80, dann QIO 80; Flash-Chip-ID vorher lesen —
  [source: flash_cache.md]
- Die heiße Schleife `ut_dot_i8` liegt im **Flash (irom0)**, nicht im IRAM, und teilt sich den Cache mit den
  gestreamten Gewichten. IRAM: 27,0 von 32 KB belegt → **~5,7 KB frei**. `__addsf3`/`__mulsf3` liegen im
  Masken-ROM, `__divsf3` im Flash — [source: eigener Build, `xtensa-lx106-elf-size`/`nm`]
- LX106: MUL16S/U, MULL, NSA vorhanden; **kein** MAC16, FPU, SEXT, Zero-Overhead-Loop, Popcount,
  Hochhalb-Multiplikation; Multiplizierer laut Cadence iterativ/mehrtaktig. Kein veröffentlichter
  Zyklen-Katalog → CCOUNT-Mikrobenchmark nötig — [source: cpu_compute.md, core-isa.h]
- Erwartbar ~3–5 Takte/MAC mit 4-Zeilen-Schleife im IRAM (statt ~8–9 heute) — [source: cpu_compute.md]
  (low, Schätzung)
- Takt: 160 MHz ist offizielles Maximum; 80 vs. 160 MHz skaliert Rechnen linear, Flash nicht → Messung bei
  beiden Takten trennt Flash- von Rechenzeit (Speicherzeit ≈ 2·T160 − T80) — [source: flash_cache.md,
  cpu_compute.md] (medium)
- `spi_flash_read` in RAM: kein DMA, CPU pollt einen 64-B-FIFO; spart nur Befehls-Overhead (~10–20 %) und
  **verstößt gegen Constitution II** („Gewichte in place aus dem Flash, nicht ins RAM kopieren“) — [source:
  flash_cache.md, constitution.md] (medium)

**Regeln, die jede Maßnahme trifft** (high, cited — constitution.md, CLAUDE.md):

- Parität III: Rechenänderungen (Float → Ganzzahl in Aufmerksamkeit, Quantisierung, Norm) brauchen dieselbe
  Änderung in `reference.py`, neue Golden-Vektoren und eine Board-Paritätsprüfung. Reine Build-Einstellungen
  (Flash-Modus/-Takt, IRAM-Platzierung) und bitgleiche Ganzzahl-Umbauten des MAC-Kerns ändern die Rechnung
  nicht.
- Budgets I: IRAM (~5,7 KB frei), DRAM fast voll (77,4 von 81,9 KB inkl. Arena); Tabellen (exp/Softmax) müssen
  in Flash/ROM-Konstanten oder in die Arena-Reserve.
- Format: Gewichts-Layout-Umbau (z. B. 4 Zeilen verschränkt, w+128 als unsigned) wäre ein UTNY-Formatwechsel
  → laut CLAUDE.md ein Feature.

## Evidence Against the Idea

- **Die Zeitaufteilung ist nicht gemessen**, nur aus Ende-zu-Ende-Zeiten und Zählungen abgeleitet. Der feste
  Anteil (Flash vs. MAC vs. Float) beruht auf Schätzungen mit breiter Spanne; Spec 011 FR-003/004 soll genau
  das messen — und hat es noch nicht. [source: lab report.md]
- **Größere Modelle bringt Tempo allein nicht**: bei int8 ist das 672-KB-Fenster der harte Deckel. Das
  Nutzerziel „größere Modelle“ hängt an Sub-Bit-Gewichten bzw. Spec 012/013, nicht an Low-Level-Tricks.
- **Die Aufmerksamkeits-Maßnahme ist kernspezifisch**: ersetzt Spec 012 den Transformer durch einen
  rekurrenten Kern, ist die Arbeit an Ganzzahl-Aufmerksamkeit verloren (der positionsabhängige Anteil
  verschwindet dann ohnehin). [source: rekurrenter-kern/decision.md]
- **QIO ist auf Billig-NodeMCUs riskant** (Boot nur in DIO, Chip-abhängige Init) — ein Gewinn, der nur auf
  manchen Boards funktioniert, widerspricht „ein klarer Code-Pfad“ (Principle V), wenn nicht sauber erkannt
  oder abgesichert. [source: flash_cache.md]
- **Assembler-Kernel** kostet Portabilität und Prüfbarkeit (Host-Build muss eine C-Variante mit gleicher
  Ausgabe behalten; Principle V). Bei ~25–30 ms MAC-Anteil ist der Gewinn begrenzt (~10–15 ms).
- **Keine externe Vorlage**: kein ESP8266-Projekt dokumentiert gemessene Gewinne einzelner Tricks; die
  einzige gemessene Hebel-Reihenfolge (slvDev) stammt vom ESP32-S3.

## Gaps & Open Questions

- [NEEDS CLARIFICATION: Gemessene Zeitaufteilung je Stufe auf dem Board (vorhandener Profiler, `/stats`) bei
  Position 2/52/104 sowie Lauf bei 80 vs. 160 MHz — liefert Spec 011 Story 1 diese Zahlen bald, oder misst
  dieser Vorgang selbst?]
- [NEEDS CLARIFICATION: Welcher Flash-Chip sitzt auf dem Board des Nutzers (`esptool.py flash_id`), und bootet
  es in DIO 80 / QIO 80?]
- [NEEDS CLARIFICATION: Zielwert: ≥ 5 Z/s (Budget) über den ganzen Kontext, oder deutlich mehr (z. B. ≥ 10 Z/s)
  als Reserve für größere/sub-bit Modelle?]
- [NEEDS CLARIFICATION: Darf die Rechnung in Aufmerksamkeit/Quantisierung geändert werden (neue Referenz,
  neue Golden-Vektoren, Qualitätsprüfung), solange 012 den Transformer noch ersetzen könnte?]
- Takte je Befehl auf dem LX106 (MUL16S, l32i aus Cache/IRAM) — nur per CCOUNT-Mikrobenchmark klärbar.

## Sources

- Repository (lokal): `runtime/src/forward.c`, `runtime/src/mathx.c`, `firmware-nodemcu/platformio.ini`,
  `firmware-nodemcu/src/main.cpp`, `bench/results/nodemcu_allgemein_board_20261124.json`,
  `.specify/memory/constitution.md`, `specs/ROADMAP.md`, `.specify/assessments/{subbit-gewichte,rekurrenter-kern}/`
- Branch `origin/claude/spec-011-kern-labor`: `specs/011-kern-labor/spec.md`, `bench/results/lab/report.md`
- Eigener Build: PlatformIO 6.2.0, espressif8266@4.2.1, `~/.platformio/platforms/espressif8266/boards/nodemcuv2.json`
- Externe Quellen (vollständige Liste mit Host und Abrufart in den Notizdateien unter `research_notes/`):
  github.com (esp8266/Arduino `doc/mmu.rst`, `boards.txt`, Core-Quellen; ESP8266_RTOS_SDK `core-isa.h`;
  esp8266/esp8266-wiki; junhuanchen/espllm; DaveBben/esp32-llm; doryiii/esp32-llm; slvDev/esp32-ai;
  microsoft/T-MAC; microsoft/BitNet; gcc libgcc `ieee754-sf.S`; newlib `ef_sqrt.c`) — policy: allowlisted.
  esp8266.com, moddable.com, docs.espressif.com, arxiv.org, bbs.espressif.com, forum.arduino.cc u. a.: Abruf
  durch Netzwerk-Policy blockiert, Aussagen nur aus Suchauszügen, in den Notizen als „(snippet)“ markiert —
  policy: auto-refused/[UNVERIFIED — fetch skipped].
