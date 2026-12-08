# Kern-Labor: Laborbericht (Spec 011)

Erzeugt aus 1 Lauf-Ergebnissen, 0 Board-Messwerten und 0 Hybrid-Ergebnissen; neuestes Ergebnis 2026-12-08. Entscheidungen nutzen die Ganzzahl-Simulation (so rechnet das Board). Ein Unterschied zählt erst über max(Rauschschwelle aus Spec 007, 2 × Seed-Streuung).

## Empfehlungen

### Spec 012: Kern (Schach, Größe 200k)

**Urteil: offen.** Noch keine Kandidaten außer T0 gemessen.

| Bedingung | Zustand | Wert | Grenze |
|---|---|---|---|
| T1 200k gemessen | nicht gemessen | – | – |

### Spec 013: Flash-Gedächtnis mit Mischer

**Urteil: offen.** Hybrid-Vorversuch noch nicht gelaufen.

| Bedingung | Zustand | Wert | Grenze |
|---|---|---|---|
| Hybrid-Vorversuch gelaufen | nicht gemessen | – | – |

### Sub-Bit-Gewichte (ternär / 2 Bit)

**Urteil: offen.** Sub-Bit-Gewichte: Kernel-Vergleich auf dem Board noch nicht gelaufen.

| Bedingung | Zustand | Wert | Grenze |
|---|---|---|---|
| bester Sub-Bit-Kernel ≥ 1.5× int8 bei gleicher Parameterzahl | nicht gemessen | – | – |

## Zeit pro Zeichen auf dem Board (Geschichte 1)

Stufenprofil: nicht gemessen (Board-Lauf `lab_board.py profile`).

## Kernvergleich Schach, Fragen (Pfad A)

| Kern | Größe | Parameter | Gewichte B | Arena B | Zustand B | F1 int | F3 int | F4 int | F1 float | F1 vs T0 | max. Frage | µs/Zeichen | Budget |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| T0 | 200k | 183.760 | 190.488 | 18.832 | 0 | 78.0 (1) | 71.4 (1) | 4.9 (1) | 78.0 (1) | Referenz | 70 | nicht gemessen | offen (Zeit) |

nicht gemessen: T0 60k, T1 60k, G 60k, S 60k, R 60k, T1 200k, G 200k, S 200k, R 200k, T0 600k, T1 600k, G 600k, S 600k, R 600k.

## Kernvergleich Chemie, Fragen (Pfad A)

nicht gemessen.

## Kernvergleich Chemie, Fließtext (S1/S2)

nicht gemessen.

## Zweites Trainingsbudget (FR-010)

nicht gemessen.

## Kernel und Kern-Schritte auf dem Board (Geschichte 3)

nicht gemessen (`lab_board.py kernels/cores/flash`).

## Hybrid-Vorversuch (Geschichte 4)

nicht gemessen.

## Offene Messungen

- Gate 012: T1 200k gemessen
- Gate 013: Hybrid-Vorversuch gelaufen
- Gate ternary: bester Sub-Bit-Kernel ≥ 1.5× int8 bei gleicher Parameterzahl
- Chemie-Fragen auf dem Spark (`configs/lab/chemie.toml --device cuda`).
