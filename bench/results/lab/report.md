# Kern-Labor: Laborbericht (Spec 011)

Erzeugt aus 5 Lauf-Ergebnissen, 0 Board-Messwerten und 0 Hybrid-Ergebnissen; neuestes Ergebnis 2026-12-09. Entscheidungen nutzen die Ganzzahl-Simulation (so rechnet das Board). Ein Unterschied zählt erst über max(Rauschschwelle aus Spec 007, 2 × Seed-Streuung).

## Empfehlungen

### Spec 012: Kern (Schach, Größe 200k)

**Urteil: offen.** Vorläufig: Spec 012 mit S bei 200k starten (3 × 80, d_ff 200, 219.600 Parameter), Arena 5840 B statt T0 18832 B (FR-022 a). Offene Bedingungen stehen als nicht gemessen in der Tabelle.

| Bedingung | Zustand | Wert | Grenze |
|---|---|---|---|
| S F1 nicht schlechter als T0 | erfüllt | 2.5 | 3.0 |
| S F3 nicht schlechter als T0 | erfüllt | 28.6 | 3.0 |
| S F4 nicht schlechter als T0 | erfüllt | -2.5 | 3.0 |
| S Arena < ½ T0 (18832 B) oder > 5 % schneller | erfüllt | 5840 | 9416 |
| S in den Produkt-Budgets (FR-001) | nicht gemessen | – | – |
| G F1 nicht schlechter als T0 | nicht erfüllt | -7.3 | 3.0 |
| G F3 nicht schlechter als T0 | erfüllt | 28.6 | 3.0 |
| G F4 nicht schlechter als T0 | erfüllt | -4.9 | 3.0 |
| G Arena < ½ T0 (18832 B) oder > 5 % schneller | erfüllt | 3920 | 9416 |
| G in den Produkt-Budgets (FR-001) | nicht gemessen | – | – |
| R F1 nicht schlechter als T0 | nicht erfüllt | -7.3 | 3.0 |
| R F3 nicht schlechter als T0 | erfüllt | 14.3 | 3.0 |
| R F4 nicht schlechter als T0 | erfüllt | 0.0 | 3.0 |
| R Arena < ½ T0 (18832 B) oder > 5 % schneller | nicht gemessen | 15488 | 9416 |
| R in den Produkt-Budgets (FR-001) | nicht gemessen | – | – |
| T1 F1 nicht schlechter als T0 | nicht erfüllt | -17.0 | 3.0 |
| T1 F3 nicht schlechter als T0 | erfüllt | 0.0 | 3.0 |
| T1 F4 nicht schlechter als T0 | erfüllt | 0.0 | 3.0 |
| T1 Arena < ½ T0 (18832 B) oder > 5 % schneller | erfüllt | 9360 | 9416 |
| T1 in den Produkt-Budgets (FR-001) | nicht gemessen | – | – |

### Spec 013: Flash-Gedächtnis mit Mischer

**Urteil: offen.** Hybrid-Vorversuch noch nicht gelaufen.

| Bedingung | Zustand | Wert | Grenze |
|---|---|---|---|
| Hybrid-Vorversuch gelaufen | nicht gemessen | – | – |

### Sub-Bit-Gewichte (ternär / 2 Bit)

**Urteil: offen.** Sub-Bit-Gewichte: Kernel-Vergleich auf dem Board steht aus.

| Bedingung | Zustand | Wert | Grenze |
|---|---|---|---|
| bester Sub-Bit-Kernel ≥ 1.5× int8 bei gleicher Parameterzahl | nicht gemessen | – | – |

## Zeit pro Zeichen auf dem Board (Geschichte 1)

Stufenprofil: nicht gemessen (Board-Lauf `lab_board.py profile`).

## Kernvergleich Schach, Fragen (Pfad A)

| Kern | Größe | Parameter | Gewichte B | Arena B | Zustand B | F1 int | F3 int | F4 int | F1 float | F1 vs T0 | max. Frage | µs/Zeichen (Board) | Tempo grob geschätzt | Budget |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| T0 | 200k | 183.760 | 190.488 | 18.832 | 0 | 78.0 (1) | 71.4 (1) | 4.9 (1) | 78.0 (1) | Referenz | 70 | nicht gemessen | 82 ms ≈ 12,2 Z/s | offen (Zeit) |
| T1 | 200k | 183.600 | 190.232 | 9.360 | 0 | 61.0 (1) | 71.4 (1) | 4.9 (1) | 61.0 (1) | schlechter (-17, Schwelle 3) | 44 | nicht gemessen | 91 ms ≈ 11,0 Z/s | offen (Zeit) |
| G | 200k | 218.328 | 226.112 | 3.920 | 1.056 | 70.7 (1) | 100.0 (1) | 0.0 (1) | 70.7 (1) | schlechter (-7.3, Schwelle 3) | Zustand | nicht gemessen | 66 ms ≈ 15,1 Z/s | offen (Zeit) |
| S | 200k | 219.600 | 231.992 | 5.840 | 2.880 | 80.5 (1) | 100.0 (1) | 2.4 (1) | 80.5 (1) | gleich (+2.5, Schwelle 3) | Zustand | nicht gemessen | 71 ms ≈ 14,0 Z/s | offen (Zeit) |
| R | 200k | 217.680 | 228.056 | 15.488 | 9.600 | 70.7 (1) | 85.7 (1) | 4.9 (1) | 73.2 (1) | schlechter (-7.3, Schwelle 3) | Zustand | nicht gemessen | 119 ms ≈ 8,4 Z/s | offen (Zeit) |

„Tempo grob geschätzt“ ist keine Messung: die Board-Messung des heutigen Modells (T0 600K, 4,8 Zeichen/s ≈ 208 ms pro Zeichen) skaliert mit den Rechenoperationen pro Zeichen (int8-MACs + Tabellenzugriffe + 10 × Software-Gleitkomma; der Faktor 10 ist angenommen, bis die Zeitaufteilung auf dem Board ihn misst). Zielwert ≥ 5 Zeichen/s.

nicht gemessen: T0 60k, T1 60k, G 60k, S 60k, R 60k, T0 600k, T1 600k, G 600k, S 600k, R 600k.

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

- Gate 012: S in den Produkt-Budgets (FR-001)
- Gate 012: G in den Produkt-Budgets (FR-001)
- Gate 012: R Arena < ½ T0 (18832 B) oder > 5 % schneller
- Gate 012: R in den Produkt-Budgets (FR-001)
- Gate 012: T1 in den Produkt-Budgets (FR-001)
- Gate 013: Hybrid-Vorversuch gelaufen
- Gate ternary: bester Sub-Bit-Kernel ≥ 1.5× int8 bei gleicher Parameterzahl
- Chemie-Fragen auf dem Spark (`configs/lab/chemie.toml --device cuda`).
