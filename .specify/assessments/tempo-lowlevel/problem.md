# Problem Definition: Mehr Tempo auf dem Board durch Low-Level-Optimierung

- **Slug**: tempo-lowlevel
- **Created**: 2026-12-08
- **Inputs used**: intake.md | research.md | reports/ESP8266 Tempo für int8 Inferenz.md

## Problem Statement

Das Produktmodell auf der NodeMCU erzeugt 4,8 Zeichen/s im Mittel und wird mit wachsender Kontextposition
langsamer (≈ 144 + 1,24 ms je Position, am Kontextende ≈ 3,7 Z/s). Damit ist das Tempo-Budget der
Constitution (≥ 5 Z/s) heute gerissen, und es bleibt keine Reserve für Modelle mit mehr Gewichtsbytes je
Zeichen. Die Zeit geht nach der Auswertung der Board-Daten überwiegend in Wartezeit auf den Flash und in
Software-Gleitkomma, nicht in die int8-Rechnung — beides sind Kosten der Umsetzung, nicht des Modells.

## Affected Users & Stakeholders

- **Users**: Wer am Board Fragen stellt — wartet ~0,2–0,27 s je Zeichen; bei längeren Fragen spürbar
  langsamer (research.md, Regression).
- **Stakeholders**:
  - Projektinhaber — will Korrektheit, Modellgröße und Tempo zugleich (intake.md); entscheidet über
    Rechenänderungen und Budgets.
  - Spec 011 / 012 — der Kernvergleich bewertet Kandidaten nach µs/Zeichen; ein schnellerer Produkt-Pfad
    verschiebt diese Rechnung (research.md, Market & Context).
  - Sub-Bit-Gewichte / Flash-Gedächtnis (013) — teilen sich dasselbe Tempo-Budget je Zeichen.

## Goals

- Das heutige Produktmodell erfüllt das Tempo-Budget **über den ganzen Kontext** (auch bei Position 104).
- Die Zeit je Zeichen ist **auf dem Board gemessen aufgeteilt** (Flash, int8-MAC, Float, Rest), nicht nur
  geschätzt; jede Maßnahme ist mit Vorher/Nachher belegt.
- Gewinne, die die Rechnung nicht ändern, kommen ohne neue Referenz und ohne Formatwechsel ins Produkt.
- Die Tempo-Reserve wird so groß, dass ein Modell mit mehr Gewichtsbytes je Zeichen (größer oder
  Sub-Bit) das Budget halten kann.

## Non-Goals

- Größere Modelle selbst: bei int8 begrenzt das 672-KB-Flash-Fenster, nicht das Tempo (research.md).
  Mehr Parameter sind Sache von Sub-Bit (Spec 011 FR-014/020) und Spec 012/013.
- Neuer Modellkern, neues Modellformat (UTNY), ternäres Training — Spec 011/012.
- Gewichte ins RAM kopieren (Constitution II), Übertakten über 160 MHz, Budgets anheben.
- Bessere Antwortqualität — Tempo darf die Qualität nur nicht verschlechtern.

## Success Metrics

- T2 (Zeichen/s, Spec 007) ≥ 5 bei jeder Kontextposition, Ziel ≥ 6 im Mittel (Baseline: 4,8 Mittel;
  ≈ 3,7 bei Position 104, abgeleitet).
- T1 (erstes Zeichen) sinkt (Baseline 178 ms Mittel, Spec 007).
- Gemessene Zeitaufteilung je Stufe bei Position 2/52/104 im Repo (Baseline: keine Board-Messung).
- Parität PC/Board 170/170, identischer Ausgabetext (Baseline: 170/170).
- IRAM, DRAM, Arena innerhalb der Budgets mit ≥ 10 % Reserve (Baseline: IRAM ~5,7 KB frei).
- Boot und Betrieb stabil auf dem Board des Nutzers mit der gewählten Flash-Einstellung (qualitativ:
  kein Absturz in einem vollständigen Spec-007-Benchmarklauf).

## Cost of Inaction

T2 bleibt unter Budget; jedes Modell, das je Zeichen mehr Bytes oder mehr Kontext braucht, wird linear
langsamer. Der Kernvergleich in 011/012 rechnet weiter mit einem unnötig langsamen Transformer als
Referenz und schätzt Tempo mit einem angenommenen Float-Faktor. Die billigsten Hebel (Flash-Takt,
IRAM) bleiben ungenutzt, obwohl sie die Rechnung nicht berühren.

## Open Questions

- [NEEDS CLARIFICATION: Welcher Flash-Chip sitzt auf dem Board des Nutzers, und bootet es in DIO 80 bzw.
  QIO 80? (`esptool.py flash_id`)]
- [NEEDS CLARIFICATION: Misst Spec 011 Story 1 das Stufenprofil des heutigen Modells bald, oder misst dieser
  Vorgang selbst? Doppelte Messungen vermeiden.]
- [NEEDS CLARIFICATION: Soll die Rechnung in Aufmerksamkeit/Softmax/Quantisierung auf Ganzzahl umgestellt
  werden, solange 012 den Transformer noch ersetzen kann?]
- [NEEDS CLARIFICATION: Zielwert über 5 Z/s hinaus (z. B. ≥ 10 Z/s) als Reserve für Sub-Bit-Modelle?]
