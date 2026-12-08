# Concept: Mehr Tempo auf dem Board durch Low-Level-Optimierung

- **Slug**: tempo-lowlevel
- **Created**: 2026-12-08
- **Recommended option**: B — Messen, dann bitgleiche Hebel ins Produkt

Zahlen: Schätzungen bei Kontextposition ≈ 52 aus research.md und dem Bericht
(`reports/ESP8266 Tempo für int8 Inferenz.md`); Ausgangswert ≈ 208 ms/Zeichen.

## Options

### Option A — Nichts Eigenes; auf Spec 011/012 warten
- **Sketch**: Kein eigener Vorgang. Spec 011 misst das Stufenprofil und die Kernel; Spec 012 baut einen neuen
  Kern, der die Aufmerksamkeit ohnehin abschafft. Tempo verbessert sich, wenn der neue Kern kommt.
- **Appetite**: none
- **Trade-offs**: Keine Doppelarbeit, keine Reibung mit 011. Aber 011 darf die Produkt-Firmware nicht ändern
  (FR-002), und 012 ist ein Formatwechsel mit offenem Ausgang. Die bitgleichen Hebel (Flash-Takt, IRAM,
  MAC-Schleife) wirken auf **jeden** Kern und bleiben liegen; T2 bleibt bis 012 unter Budget. 011 schätzt
  das Tempo aller Kandidaten vom langsamen heutigen Pfad aus.
- **Rabbit holes**: —

### Option B — Messen, dann bitgleiche Hebel ins Produkt (empfohlen)
- **Sketch**: Erst wird auf dem Board gemessen, wohin die Zeit geht: vorhandener Stufenprofiler bei Position
  2/52/104, derselbe Lauf bei 80 und 160 MHz CPU-Takt (trennt Flash- von Rechenzeit), Flash-Chip-ID. Dann
  kommen nur Maßnahmen ins Produkt, die **die Rechnung nicht ändern**: Flash-Takt 80 MHz (DIO, QIO nur
  wenn der Chip es sicher kann), heiße Schleifen und `__divsf3` ins IRAM, eine schnellere int8-MAC-Schleife
  mit bitgleichem Ergebnis (mehrere Zeilen je Durchlauf, billigere Vorzeichenbehandlung) bei unverändertem
  UTNY-Format. Jede Maßnahme mit Vorher/Nachher auf dem Board; Parität 170/170 bleibt.
  Erwartung: ≈ 150–170 ms → ≈ 6–6,7 Z/s im Mittel, ≥ 5 Z/s auch am Kontextende (Schätzung).
- **Appetite**: small (Tage), plus Board-Zeit beim Nutzer
- **Trade-offs**: Gewinnt das Budget zurück, ohne Referenz, Golden-Vektoren oder Format anzufassen; wirkt
  auch für jeden späteren Kern (Flash-Strom und MAC-Schleife sind kernunabhängig). Opfert die größten
  Einzelgewinne der Aufmerksamkeit (Float), die nur der Transformer hat. Risiko: Flash 80 MHz / QIO bootet
  nicht auf jedem Board; Gewinn des MAC-Umbaus klein (~10–15 ms); die Schätzung des Flash-Anteils kann
  um ±20 ms danebenliegen.
- **Rabbit holes**: QIO auf unbekannten Flash-Chips (Init-Hook im Arduino-Core leer) — nur mit Erkennung
  oder gar nicht; Assembler statt C (Portabilität, Host-Build) — nur wenn C mit Disassembly-Kontrolle nicht
  reicht; IRAM-Budget (~5,7 KB frei) nicht über 90 % füllen.

### Option C — B plus Ganzzahl-Aufmerksamkeit und Ganzzahl-Quantisierung
- **Sketch**: Zusätzlich zu B werden Wertmischung, Softmax und Quantisierung von Software-Float auf Ganzzahl
  (Tabellen, Festkomma) umgestellt — in C und in `reference.py`, mit neuen Golden-Vektoren und einer
  Qualitätsprüfung nach Spec 007. Die Zeit je Zeichen wird fast unabhängig von der Kontextposition.
  Erwartung: ≈ 75–110 ms → ≈ 9–13 Z/s (Schätzung).
- **Appetite**: medium (Wochen)
- **Trade-offs**: Größter Gewinn (≈ 50 ms bei Position 52, ≈ 100 ms bei 104). Aber Rechenänderung mit
  voller Paritätsarbeit (Constitution III) und Qualitätsrisiko; **transformerspezifisch** — ersetzt Spec 012
  den Transformer durch einen rekurrenten Kern, ist die Arbeit verloren.
- **Rabbit holes**: Rundungsgleichheit PC/Board bei neuen Festkomma-Formeln; Qualitätsverlust durch
  quantisierte Softmax; Tabellen im knappen DRAM.

## Recommendation

**Option B.** Sie trifft das wichtigste Ziel (Budget über den ganzen Kontext, gemessene Aufteilung) mit dem
kleinsten Risiko: keine Rechenänderung, kein Formatwechsel, Nutzen auch für jeden späteren Kern. Option C
hat den größeren Hebel, hängt aber an der offenen Kernentscheidung: Sie wird erst dann sinnvoll, wenn der
Laborbericht von Spec 011 bzw. Spec 012 den Transformer behält. Dann ist C ein eigener, späterer Vorgang
(Wiedervorlage, siehe decision.md). Option A lässt das Budget bis 012 gerissen, obwohl billige, bitgleiche
Hebel vorhanden sind.

Abgrenzung zu Spec 011: 011 misst in einer **eigenen Labor-Firmware** und darf die Produkt-Firmware nicht
ändern (FR-002); Produkt-Kernel sind ausdrücklich außerhalb von 011. Option B ändert genau die
Produkt-Firmware. Liegt das Stufenprofil aus 011 Story 1 schon vor, nutzt B es als Ausgangsmessung statt
neu zu messen; die Kernel-Ergebnisse aus 011 FR-014 (int8-Varianten) können die MAC-Schleife von B
informieren. B ist damit kein Zusatz zu 011, sondern der Produkt-Schritt, den 011 nicht machen darf.

## Out of Scope (for the recommended option)

- Jede Änderung der Rechnung (Float → Ganzzahl in Aufmerksamkeit, Softmax, Quantisierung, Norm) — Option C,
  später.
- Neues Gewichts-Layout oder UTNY-Formatwechsel; Sub-Bit-Gewichte; neuer Kern (Spec 011/012).
- Gewichte oder Zeilenpuffer per `spi_flash_read` ins RAM (Constitution II, kein DMA, Gewinn gering).
- Übertakten über 160 MHz; Budgetänderungen.
- QIO ohne sichere Erkennung des Flash-Chips.

## Assumptions to Validate

- Der feste Anteil (~144 ms) besteht zu einem großen Teil (≈ 70–90 ms) aus Flash-Wartezeit, die mit dem
  SPI-Takt skaliert (Messung 80 vs. 160 MHz CPU, Flash 40 vs. 80 MHz).
- Das Board des Nutzers bootet stabil mit Flash 80 MHz (DIO); QIO nur, wenn Chip-ID und Test es erlauben.
- Hot-Loop-Code im IRAM spart messbar Cache-Misses (≥ 5 ms) und passt in ≤ 2 KB IRAM.
- Eine bitgleiche C-Variante der MAC-Schleife erreicht deutlich weniger Befehle je MAC als heute (31 je 4),
  ohne Assembler; Host-Build bleibt identisch.
- Option B allein bringt T2 bei Position 104 auf ≥ 5 Z/s (heute ≈ 3,7) — sonst wird C früher nötig.
