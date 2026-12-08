# Decision: Mehr Tempo auf dem Board durch Low-Level-Optimierung

- **Slug**: tempo-lowlevel
- **Decided**: 2026-12-08
- **Verdict**: go (Option B: messen, dann bitgleiche Hebel in die Produkt-Firmware) — Empfehlung
- **Freigabe durch den Nutzer**: 2026-12-08, mit Bedingung. Go für Option B in der kernunabhängigen
  Fassung (Abschnitt „Freigabe“ unten). **Start erst auf Kommando des Nutzers**, nachdem das Kern-Labor
  (Spec 011) auf dem Board gemessen hat und so die Referenz liefert. Bis dahin ruht „Spec 015: tempo-board“.
  (Die erste Übergabe ging am 2026-12-08 an „Features“, bevor die Regel „go nur mit Freigabe“, CLAUDE.md
  PR #26, hier ankam; Spec 015 wurde daraufhin angehalten.)

## Freigabe (2026-12-08)

Entscheidung des Nutzers:

1. **Reihenfolge**: Zuerst misst das Kern-Labor (Spec 011) auf dem Board: Stufenprofil und Zeitaufteilung
   des heutigen Modells (FR-003/004), Kernel-Vergleich (FR-014). Das ist die Referenz. Erst danach startet
   Spec 015, und zwar auf ausdrückliches Kommando des Nutzers.
2. **Zuschnitt kernunabhängig**: Spec 015 optimiert nicht „den Transformer“, sondern die Bausteine, die
   jeder Kern nutzt: Flash-Takt/-Modus, Rechenschleifen im IRAM, schnellere int8-Matrix-Vektor-Schleife
   (bitgleich, Format unverändert). Der heutige Transformer ist nur das Messobjekt, weil er als einziger
   schon auf dem Board läuft. Spec 012 (neuer Kern, z. B. sLSTM oder minGRU) übernimmt diese Bausteine.
3. **Transformer-spezifisches** (Ganzzahl-Aufmerksamkeit, Option C) bleibt Wiedervorlage; das rekurrente
   Gegenstück (Sigmoid/tanh per Tabelle) gehört zu Spec 011 FR-015 und Spec 012.
4. **Nicht weiterverfolgt** (vorerst): Modelle oberhalb des 1-MB-Fensters per Streaming-Puffer, was eine
   Änderung von Constitution II bräuchte.

Bei Start von Spec 015 gilt die Übergabe unten mit diesen Änderungen; liegt die Board-Messung aus 011 vor,
ersetzt sie die erste Messphase von Option B (nur noch fehlende Messungen ergänzen, z. B. 80 vs. 160 MHz,
Flash-Chip-ID).
- **Artifacts reviewed**: intake.md | research.md | problem.md | concept.md
  (+ reports/ESP8266 Tempo für int8 Inferenz.md, research_notes/)

## Scorecard

| Criterion | Rating | Justification |
|-----------|--------|---------------|
| Problem validity | strong | T2 4,8 Z/s < Budget 5; Regression auf Board-Daten zeigt ≈ 144 + 1,24 ms/Position, am Kontextende ≈ 3,7 Z/s (research.md) |
| Evidence strength | adequate | Ende-zu-Ende-Zeiten gemessen (r = 0,98), Build-Fakten selbst geprüft (Flash DIO 40 MHz, MAC-Schleife im Flash, Soft-Float-Lage). Die Aufteilung des festen Anteils ist geschätzt, externe ESP8266-Zahlen dünn — darum misst Option B zuerst |
| Value vs. inaction | strong | Nichtstun lässt das Budget bis Spec 012 gerissen; die billigsten Hebel berühren weder Rechnung noch Format und wirken für jeden Kern (problem.md) |
| Feasibility / appetite | strong | Option B small: Build-Einstellungen, IRAM-Attribute, eine C-Schleife; Profiler und Benchmark (Spec 007) existieren schon |
| Strategic fit | strong | Constitution I (Tempo-Budget) und II (Float nur mit Messung) verlangen genau das; Roadmap 011 fordert die Aufteilung; 011 darf die Produkt-Firmware nicht ändern (FR-002) |
| Risk posture | adequate | Bekannt: Boot mit 80 MHz/QIO boardabhängig (nur mit Chip-ID und Rückfall), Schätzfehler ±20 ms, IRAM knapp. Gegenmittel: Messung vor jeder Maßnahme, QIO nur mit Erkennung, IRAM-Reserve ≥ 10 % |

## Verdict & Rationale

**go für Option B.** Das Problem ist gemessen (Budget gerissen, Zeit wächst mit der Position), und die
Code-Prüfung zeigt billige, bitgleiche Hebel, die heute ungenutzt sind: Der Flash läuft im Board-Standard
DIO bei 40 MHz, die MAC-Schleife liegt im Flash und konkurriert im 32-KB-Cache mit den 569 KB Gewichten je
Zeichen, und sie braucht 31 Befehle je 4 MACs. Keine dieser Maßnahmen ändert Rechnung, Format oder Parität;
sie wirken auch für einen späteren Kern aus Spec 012. Weil die Aufteilung des festen Anteils nur geschätzt
ist (Evidence adequate, nicht strong), beginnt der Vorgang mit einer Board-Messung und belegt jede Maßnahme
mit Vorher/Nachher.

Abgrenzung: kein Zusatz zu Spec 011. 011 misst in einer eigenen Labor-Firmware und schließt Produkt-Kernel
und Änderungen der Produkt-Firmware aus; dieser Vorgang ist der Produkt-Schritt. Liegt das Stufenprofil aus
011 Story 1 vor, wird es als Ausgangsmessung genutzt, nicht doppelt gemessen. Es ist **ein** Vorgang; die
Ganzzahl-Aufmerksamkeit (Option C) ist kein zweiter Vorgang jetzt, sondern eine Wiedervorlage (unten).

Zur Erwartung des Nutzers: Tempo allein macht bei int8 keine größeren Modelle möglich — das 672-KB-Fenster ist
zu 87 % belegt. Option B schafft die Tempo-Reserve, die größere Modelle über Sub-Bit-Gewichte oder einen
neuen Kern (011/012) später brauchen.

**Wiedervorlage Option C** (Ganzzahl-Wertmischung, Softmax per Tabelle, Quantisierung ohne Division; ≈ 50 ms
bei Position 52, ≈ 100 ms bei 104): als neues Assessment oder direkt Spec, sobald der Laborbericht 011 bzw.
die Entscheidung zu 012 den Transformer als Produktkern behält, oder wenn Option B T2 bei Position 104 nicht
auf ≥ 5 Z/s bringt.

## If needs-clarification

- Entfällt (go). Die offenen Fragen blockieren den Start nicht; sie stehen unten.

## If go — Handoff to `/speckit-specify`

- **Problem**: Das Produktmodell auf der NodeMCU erzeugt 4,8 Z/s (Budget ≥ 5) und wird mit der
  Kontextposition langsamer (≈ 144 + 1,24 ms je Position, ≈ 3,7 Z/s am Kontextende). Die Zeit geht nach den
  Board-Daten vor allem in Flash-Wartezeit und Software-Gleitkomma, nicht in die int8-Rechnung.
- **Chosen approach**: Option B — erst auf dem Board messen (Stufenprofil bei Position 2/52/104 mit dem
  vorhandenen Profiler, derselbe Lauf bei 80 und 160 MHz CPU-Takt, Flash-Chip-ID), dann nur bitgleiche
  Maßnahmen in die Produkt-Firmware: (1) Flash-Takt 80 MHz (DIO; QIO nur bei sicher erkanntem Chip),
  (2) heiße Schleifen (`ut_dot_i8`/`ut_matvec`, ggf. `__divsf3`) ins IRAM, (3) schnellere int8-MAC-Schleife
  in C mit bitgleichem Ergebnis bei unverändertem UTNY-Format (mehrere Zeilen je Durchlauf, billigere
  Vorzeichenbehandlung; Disassembly als Kontrolle). Jede Maßnahme mit Vorher/Nachher-Messung.
- **In scope / out of scope**: In: Board-Messung der Zeitaufteilung, Flash-Modus/-Takt in `platformio.ini`,
  IRAM-Platzierung, bitgleiche MAC-Schleife, Doku der Messwerte in `specs/NNN/measurements.md`. Out:
  jede Änderung der Rechnung (Float → Ganzzahl in Aufmerksamkeit/Softmax/Quantisierung/Norm = Option C,
  Wiedervorlage), Gewichts-Layout/Formatwechsel, Sub-Bit, neuer Kern (011/012), Gewichte ins RAM kopieren
  (Constitution II), Übertakten > 160 MHz, Budgetänderungen, QIO ohne Chip-Erkennung.
- **Success metrics**: T2 ≥ 5 Z/s bei jeder Kontextposition (heute ≈ 3,7 bei Position 104), Ziel ≥ 6 Z/s im
  Mittel (heute 4,8); T1 sinkt (heute 178 ms); gemessene Zeitaufteilung je Stufe im Repo; Parität 170/170
  und identischer Ausgabetext; IRAM/DRAM/Arena mit ≥ 10 % Reserve; ein vollständiger Spec-007-Lauf ohne
  Absturz mit der neuen Flash-Einstellung.
- **Carried-forward open questions**:
  - Welcher Flash-Chip sitzt auf dem Board des Nutzers, bootet es mit DIO 80 bzw. QIO 80?
  - Liefert Spec 011 Story 1 das Stufenprofil rechtzeitig, oder misst dieser Vorgang selbst?
  - Skaliert der Cache-Miss-Aufwand mit dem SPI-Takt (der Gewinn von 80 MHz hängt daran, ±20 ms)?
  - Zielwert über 5 Z/s hinaus als Reserve für Sub-Bit-Modelle?
  - Einordnung nach CLAUDE.md: keine Änderung an Format, Parität oder Budget — trotzdem Feature, weil sich
    die Produkt-Firmware und gemessene Budgetwerte ändern und die Board-Messung beim Nutzer liegt.
  - Hinweis an Spec 011: dessen Tempo-Schätzung („10 × Software-Gleitkomma angenommen“) und Referenzwert
    208 ms ändern sich, sobald dieser Vorgang liefert.
- **Quellen für die Spec**: `.specify/assessments/tempo-lowlevel/research.md`,
  `.specify/assessments/tempo-lowlevel/reports/ESP8266 Tempo für int8 Inferenz.md` (Rangliste der Hebel),
  `.specify/assessments/tempo-lowlevel/research_notes/ESP8266 Tempo für int8 Inferenz/code_analysis.md`.
