# Problem Definition: Ternäre und 2-Bit-Gewichte

- **Slug**: subbit-gewichte
- **Created**: 2026-12-08
- **Inputs used**: intake.md | research.md

## Problem Statement

Das Netz auf der NodeMCU kann bei int8 nicht mehr wachsen, weil der gemappte Modellbereich zu 87 %
belegt ist, und es erzeugt Text schon heute knapp unter dem Tempo-Budget (4,8 statt 5 Zeichen/s).
Ob weniger Bits pro Gewicht eines der beiden Probleme lösen, ohne das andere zu verschärfen, weiß
niemand, weil auf diesem Chip nie gemessen wurde, wohin die Zeit pro Zeichen geht.

## Affected Users & Stakeholders

- **Users**: Wer mit dem Board spricht — merkt das Tempo (T1/T2/T3) und die Sprachqualität (S1/S3).
  Ein Wunsch nach mehr Parametern ist nicht dokumentiert (research.md).
- **Stakeholders**: Projektinhaber — entscheidet über Roadmap 011–013; Sessions `rekurrenter-kern`
  und `flash-ngramm-mischer` — ihre Kerne und Flash-Zugriffe teilen sich dasselbe Zeit- und
  Flash-Budget.

## Goals

- Wissen, ob ein 2-Bit- oder ternärer Rechenweg auf dem ESP8266 pro Zeichen schneller ist als int8,
  bei gleicher Parameterzahl.
- Wissen, wie viel Qualität (S1) ternär im gewählten Kern kostet.
- Falls beides trägt: Spielraum für ein größeres Netz im heutigen 672-KB-Bereich, ohne das
  Tempo-Budget zu reißen.

## Non-Goals

- Mehr Faktenwissen in den Gewichten (liegt im Wissens-Image, Spec 008).
- Ein anderer Modellkern (Vorgang `rekurrenter-kern`).
- Flash außerhalb des gemappten Megabytes für Gewichte nutzen (würde Constitution II berühren).
- KV-Cache auf 2 Bit (Ideenspeicher, nur falls der Transformer bleibt).

## Success Metrics

- Matvec-Zeit pro Gewicht auf dem Board, Sub-Bit gegen int8, inkl. Entpacken (baseline: unbekannt).
- Anteil Flash-Wartezeit an der Zeit pro Zeichen (baseline: unbekannt; Schätzung aus 005: 30–60 von
  90–120 ms, gemessen gesamt ca. 200 ms).
- T2 bei gleicher Parameterzahl (baseline: 4,8 Zeichen/s); S1 bei gleichem Flash (baseline 13,3 Bit
  pro Zeichen, `chemie-nodemcu`).
- R1 Arena-Spitze ≤ 36 KB trotz eventueller Lookup-Tabellen (baseline: 35.504 B).

## Cost of Inaction

Kurzfristig keine: Kein Roadmap-Schritt braucht ein größeres Netz, und die Faktenqualität kommt aus
dem Wissens-Image. Mittelfristig bleibt eine mögliche Tempo-Reserve ungenutzt, während T2 unter dem
Budget liegt; und ein Kern-Wechsel (Spec 012) würde ohne diese Messung ein Format festlegen, das man
später für Sub-Bit noch einmal ändern müsste.

## Open Questions

- [NEEDS CLARIFICATION: Zeitaufteilung pro Zeichen auf dem Board (Flash / MAC / Gleitkomma).]
- [NEEDS CLARIFICATION: Matvec int8 gegen 2-Bit/ternär/Lookup auf dem Board.]
- [NEEDS CLARIFICATION: S1-Verlust ternär im gewählten Kern bei 200K/600K (hängt an `rekurrenter-kern`).]
- [NEEDS CLARIFICATION: Arena-Kosten von Lookup-Tabellen bei 512er-Zeilen.]
