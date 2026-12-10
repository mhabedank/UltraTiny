# Kern-Labor: Laborbericht (Spec 011)

Erzeugt aus 18 Lauf-Ergebnissen, 55 Board-Messwerten und 1 Hybrid-Ergebnissen; neuestes Ergebnis 2026-12-09. Entscheidungen nutzen die Ganzzahl-Simulation (so rechnet das Board). Ein Unterschied zählt erst über max(Rauschschwelle aus Spec 007, 2 × Seed-Streuung).

## Empfehlungen

### Spec 012: Kern (Chemie, Größe 600k)

**Urteil: offen.** Vorläufig: Spec 012 mit R bei 600k starten (4 × 112, d_ff 336, 546.448 Parameter), Arena 25968 B statt T0 35552 B (FR-022 a). Offene Bedingungen stehen als nicht gemessen in der Tabelle.

| Bedingung | Zustand | Wert | Grenze |
|---|---|---|---|
| R F1 nicht schlechter als T0 | erfüllt | -2.3 | 3.0 |
| R F3 nicht schlechter als T0 | erfüllt | -1.0 | 3.0 |
| R F4 nicht schlechter als T0 | erfüllt | 1.6 | 3.0 |
| R Arena < ½ T0 (35552 B) oder > 5 % schneller | erfüllt | 25968 | 17776 |
| R und T0 mit mindestens 3 Seeds (FR-006) | nicht gemessen | 1 | 3 |
| R in den Produkt-Budgets (FR-001) | erfüllt | – | – |
| G F1 nicht schlechter als T0 | nicht erfüllt | -6.6 | 3.0 |
| G F3 nicht schlechter als T0 | erfüllt | -1.0 | 3.0 |
| G F4 nicht schlechter als T0 | erfüllt | 2.8 | 3.0 |
| G Arena < ½ T0 (35552 B) oder > 5 % schneller | erfüllt | 6432 | 17776 |
| G und T0 mit mindestens 3 Seeds (FR-006) | nicht gemessen | 1 | 3 |
| G in den Produkt-Budgets (FR-001) | erfüllt | – | – |
| S F1 nicht schlechter als T0 | nicht erfüllt | -7.4 | 3.0 |
| S F3 nicht schlechter als T0 | erfüllt | -1.9 | 3.0 |
| S F4 nicht schlechter als T0 | nicht erfüllt | 3.1 | 3.0 |
| S Arena < ½ T0 (35552 B) oder > 5 % schneller | erfüllt | 10944 | 17776 |
| S und T0 mit mindestens 3 Seeds (FR-006) | nicht gemessen | 1 | 3 |
| S in den Produkt-Budgets (FR-001) | erfüllt | – | – |
| T1 F1 nicht schlechter als T0 | nicht erfüllt | -8.1 | 3.0 |
| T1 F3 nicht schlechter als T0 | nicht erfüllt | -3.8 | 3.0 |
| T1 F4 nicht schlechter als T0 | nicht erfüllt | 3.5 | 3.0 |
| T1 Arena < ½ T0 (35552 B) oder > 5 % schneller | erfüllt | 15376 | 17776 |
| T1 und T0 mit mindestens 3 Seeds (FR-006) | nicht gemessen | 1 | 3 |
| T1 in den Produkt-Budgets (FR-001) | nicht erfüllt | – | – |

### Spec 012: Gegenprobe Schach

**Urteil: offen.** Vorläufig: Spec 012 mit S bei 200k starten (3 × 80, d_ff 200, 219.600 Parameter), Arena 5840 B statt T0 18832 B (FR-022 a). Offene Bedingungen stehen als nicht gemessen in der Tabelle.

| Bedingung | Zustand | Wert | Grenze |
|---|---|---|---|
| S F1 nicht schlechter als T0 | erfüllt | 2.5 | 3.0 |
| S F3 nicht schlechter als T0 | erfüllt | 28.6 | 3.0 |
| S F4 nicht schlechter als T0 | erfüllt | -2.5 | 3.0 |
| S Arena < ½ T0 (18832 B) oder > 5 % schneller | erfüllt | 5840 | 9416 |
| S und T0 mit mindestens 3 Seeds (FR-006) | nicht gemessen | 1 | 3 |
| S in den Produkt-Budgets (FR-001) | erfüllt | – | – |
| G F1 nicht schlechter als T0 | nicht erfüllt | -7.3 | 3.0 |
| G F3 nicht schlechter als T0 | erfüllt | 28.6 | 3.0 |
| G F4 nicht schlechter als T0 | erfüllt | -4.9 | 3.0 |
| G Arena < ½ T0 (18832 B) oder > 5 % schneller | erfüllt | 3920 | 9416 |
| G und T0 mit mindestens 3 Seeds (FR-006) | nicht gemessen | 1 | 3 |
| G in den Produkt-Budgets (FR-001) | erfüllt | – | – |
| R F1 nicht schlechter als T0 | nicht erfüllt | -7.3 | 3.0 |
| R F3 nicht schlechter als T0 | erfüllt | 14.3 | 3.0 |
| R F4 nicht schlechter als T0 | erfüllt | 0.0 | 3.0 |
| R Arena < ½ T0 (18832 B) oder > 5 % schneller | erfüllt | 15488 | 9416 |
| R und T0 mit mindestens 3 Seeds (FR-006) | nicht gemessen | 1 | 3 |
| R in den Produkt-Budgets (FR-001) | erfüllt | – | – |
| T1 F1 nicht schlechter als T0 | nicht erfüllt | -17.0 | 3.0 |
| T1 F3 nicht schlechter als T0 | erfüllt | 0.0 | 3.0 |
| T1 F4 nicht schlechter als T0 | erfüllt | 0.0 | 3.0 |
| T1 Arena < ½ T0 (18832 B) oder > 5 % schneller | erfüllt | 9360 | 9416 |
| T1 und T0 mit mindestens 3 Seeds (FR-006) | nicht gemessen | 1 | 3 |
| T1 in den Produkt-Budgets (FR-001) | erfüllt | – | – |

### Spec 013: Flash-Gedächtnis mit Mischer

**Urteil: offen.** Spec 013 noch nicht entschieden: Bedingungen ohne Messung sind offen. Die PC-Bedingungen sind erfüllt.

| Bedingung | Zustand | Wert | Grenze |
|---|---|---|---|
| S1 Mischung@1 MB um mehr als die Rauschschwelle unter Kern allein (3 Seeds) | erfüllt | 0.3599 | 0.0932 |
| Gewinn wächst mit der Tabellengröße | erfüllt | 0.25: 0.2748, 1: 0.3599 | – |
| 8 zufällige Flash-Lesezugriffe < 5 % der Zeit pro Zeichen | erfüllt | 0.0014 | 0.05 |
| S3 nicht schlechter (Bewertungsbogen) | nicht gemessen | – | – |

### Sub-Bit-Gewichte (ternär / 2 Bit)

**Urteil: go.** Ternäres Training verfolgen: lut/512 ist 3.095× so schnell wie int8 (FR-020).

| Bedingung | Zustand | Wert | Grenze |
|---|---|---|---|
| bester Sub-Bit-Kernel ≥ 1.5× int8 bei gleicher Parameterzahl | erfüllt | 3.095 | 1.5 |

## Zeit pro Zeichen auf dem Board (Geschichte 1)

| Stufe | µs @2 | µs @52 | µs @104 |
|---|---|---|---|
| attn | 5043.0 | 66851.0 | 130702.0 |
| embed | 338.0 | 344.0 | 342.0 |
| ffn | 86022.0 | 86142.0 | 86332.0 |
| head | 3093.0 | 3084.0 | 3095.0 |
| norm | 3980.0 | 3991.0 | 3988.0 |
| qkv | 24439.0 | 24511.0 | 24591.0 |
| wo | 16203.0 | 16325.0 | 16298.0 |
| total | 139133.0 | 201264.0 | 265365.0 |
| Summe Stufen / gesamt | 100.0% | 100.0% | 100.0% |

Aufteilung bei Position 52 (201264.0 µs pro Zeichen): Flash-Wartezeit 33.5%, int8-MAC 20.7%, Attention 33.2%, Quantisierung 8.0%, Reskalierung 2.4%, Normen 2.0%, Rest 0.2%. Methode (research R10, nach der ersten Board-Messung korrigiert): Ein Matvec mit 128 × 128 liegt im Flash-Cache (aus Flash und aus RAM gleich schnell), sein Tempo pro Gewicht ist die reine MAC-Zeit. Die Matvec-Stufen des Modells streamen 600 KB pro Zeichen; was sie über MAC, Reskalierung und Quantisierung hinaus brauchen, ist Flash-Wartezeit.

## Kernvergleich Schach, Fragen (Pfad A)

| Kern | Größe | Parameter | Gewichte B | Arena B | Zustand B | F1 int | F3 int | F4 int | F1 float | F1 vs T0 | max. Frage | µs/Zeichen (Board) | Tempo grob geschätzt | Budget |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| T0 | 200k | 183.760 | 190.488 | 18.832 | 0 | 78.0 (1) | 71.4 (1) | 4.9 (1) | 78.0 (1) | Referenz | 70 | 85995.2 (Schätzung) | 82 ms ≈ 12,2 Z/s | ok |
| T1 | 200k | 183.600 | 190.232 | 9.360 | 0 | 61.0 (1) | 71.4 (1) | 4.9 (1) | 61.0 (1) | schlechter (-17, Schwelle 3) | 44 | 86115.8 (Schätzung) | 91 ms ≈ 11,0 Z/s | ok |
| G | 200k | 218.328 | 226.112 | 3.920 | 1.056 | 70.7 (1) | 100.0 (1) | 0.0 (1) | 70.7 (1) | schlechter (-7.3, Schwelle 3) | Zustand | 57905.0 | 66 ms ≈ 15,1 Z/s | ok |
| S | 200k | 219.600 | 231.992 | 5.840 | 2.880 | 80.5 (1) | 100.0 (1) | 2.4 (1) | 80.5 (1) | gleich (+2.5, Schwelle 3) | Zustand | 62703.0 | 71 ms ≈ 14,0 Z/s | ok |
| R | 200k | 217.680 | 228.056 | 15.488 | 9.600 | 70.7 (1) | 85.7 (1) | 4.9 (1) | 73.2 (1) | schlechter (-7.3, Schwelle 3) | Zustand | 74844.0 | 119 ms ≈ 8,4 Z/s | ok |

„Tempo grob geschätzt“ ist keine Messung: die Board-Messung des heutigen Modells (T0 600K, 4,8 Zeichen/s ≈ 208 ms pro Zeichen) skaliert mit den Rechenoperationen pro Zeichen (int8-MACs + Tabellenzugriffe + 10 × Software-Gleitkomma; der Faktor 10 ist angenommen, bis die Zeitaufteilung auf dem Board ihn misst). Zielwert ≥ 5 Zeichen/s.

nicht gemessen: T0 60k, T1 60k, G 60k, S 60k, R 60k, T0 600k, T1 600k, G 600k, S 600k, R 600k.

## Kernvergleich Chemie, Fragen (Pfad A)

| Kern | Größe | Parameter | Gewichte B | Arena B | Zustand B | F1 int | F3 int | F4 int | F1 float | F1 vs T0 | max. Frage | µs/Zeichen (Board) | Tempo grob geschätzt | Budget |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| T0 | 200k | 180.240 | 186.888 | 18.800 | 0 | 80.9 (1) | 71.4 (1) | 7.8 (1) | 80.9 (1) | Referenz | 70 | 85090.3 (Schätzung) | 81 ms ≈ 12,4 Z/s | ok |
| T1 | 200k | 180.080 | 186.632 | 9.328 | 0 | 70.4 (1) | 56.2 (1) | 12.5 (1) | 71.6 (1) | schlechter (-10.5, Schwelle 3) | 44 | 85210.8 (Schätzung) | 90 ms ≈ 11,1 Z/s | ok |
| G | 200k | 181.520 | 188.648 | 3.856 | 960 | 83.3 (1) | 76.2 (1) | 5.4 (1) | 84.0 (1) | gleich (+2.4, Schwelle 3) | Zustand | 48142.8 (skaliert) | 57 ms ≈ 17,6 Z/s | ok |
| S | 200k | 219.920 | 232.328 | 6.864 | 2.880 | 80.2 (1) | 72.4 (1) | 5.4 (1) | 80.2 (1) | gleich (-0.7, Schwelle 3) | Zustand | 62794.4 (skaliert) | 71 ms ≈ 14,0 Z/s | ok |
| R | 200k | 218.000 | 228.392 | 15.504 | 9.600 | 82.1 (1) | 81.0 (1) | 2.3 (1) | 82.1 (1) | gleich (+1.2, Schwelle 3) | Zustand | 74954.0 (skaliert) | 120 ms ≈ 8,4 Z/s | ok |
| T0 | 600k | 584.576 | 598.296 | 35.552 | 0 | 88.3 (1) | 78.1 (1) | 2.3 (1) | 88.7 (1) | Referenz | 70 | 201264.0 | 208 ms ≈ 4,8 Z/s | über Budget |
| T1 | 600k | 560.000 | 572.952 | 15.376 | 0 | 80.2 (1) | 74.3 (1) | 5.8 (1) | 80.2 (1) | schlechter (-8.1, Schwelle 3) | 70 | 239990.5 (Schätzung) | 226 ms ≈ 4,4 Z/s | über Budget |
| G | 600k | 604.032 | 618.776 | 6.432 | 2.048 | 81.7 (1) | 77.1 (1) | 5.1 (1) | 81.7 (1) | schlechter (-6.6, Schwelle 3) | Zustand | 145834.6 (skaliert) | 164 ms ≈ 6,1 Z/s | ok |
| S | 600k | 593.040 | 616.360 | 10.944 | 5.376 | 80.9 (1) | 76.2 (1) | 5.4 (1) | 80.2 (1) | schlechter (-7.4, Schwelle 3) | Zustand | 152197.0 (skaliert) | 171 ms ≈ 5,9 Z/s | ok |
| R | 600k | 546.448 | 565.288 | 25.968 | 17.920 | 86.0 (1) | 77.1 (1) | 3.9 (1) | 86.0 (1) | gleich (-2.3, Schwelle 3) | Zustand | 165693.8 (skaliert) | 250 ms ≈ 4,0 Z/s | ok |

„Tempo grob geschätzt“ ist keine Messung: die Board-Messung des heutigen Modells (T0 600K, 4,8 Zeichen/s ≈ 208 ms pro Zeichen) skaliert mit den Rechenoperationen pro Zeichen (int8-MACs + Tabellenzugriffe + 10 × Software-Gleitkomma; der Faktor 10 ist angenommen, bis die Zeitaufteilung auf dem Board ihn misst). Zielwert ≥ 5 Zeichen/s.

nicht gemessen: T0 60k, T1 60k, G 60k, S 60k, R 60k.

## Kernvergleich Chemie, Fließtext (S1/S2)

| Kern | Größe | Parameter | Gewichte B | Arena B | Zustand B | S1 int | S2 int | S1 float | S1 vs T0 | max. Frage | µs/Zeichen (Board) | Tempo grob geschätzt | Budget |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| G | 200k | 217.800 | 225.560 | 4.160 | 1.056 | 4.07 ± 0.05 (3) | 0.0 ± 0.0 (3) | 4.07 ± 0.05 (3) | nicht gemessen | Zustand | 57765.0 (skaliert) | 66 ms ≈ 15,1 Z/s | ok |

„Tempo grob geschätzt“ ist keine Messung: die Board-Messung des heutigen Modells (T0 600K, 4,8 Zeichen/s ≈ 208 ms pro Zeichen) skaliert mit den Rechenoperationen pro Zeichen (int8-MACs + Tabellenzugriffe + 10 × Software-Gleitkomma; der Faktor 10 ist angenommen, bis die Zeitaufteilung auf dem Board ihn misst). Zielwert ≥ 5 Zeichen/s.

nicht gemessen: T0 60k, T1 60k, G 60k, S 60k, R 60k, T0 200k, T1 200k, S 200k, R 200k, T0 600k, T1 600k, G 600k, S 600k, R 600k.

## Zweites Trainingsbudget (FR-010)

nicht gemessen.

## Kernel und Kern-Schritte auf dem Board (Geschichte 3)

| Benchmark | µs Median | µs schlechtester | Wdh. | Arena B | Prüfsumme Host |
|---|---|---|---|---|---|
| core/G/218328@1 | 57767.0 | 57.830 | 5 | 4.192 | gleich |
| core/G/218328@50 | 57905.0 | 57.916 | 5 | 4.192 | gleich |
| core/G/603520@1 | 145467.0 | 145.580 | 5 | 6.416 | gleich |
| core/G/603520@50 | 145711.0 | 145.711 | 5 | 6.416 | gleich |
| core/R/217680@1 | 73068.0 | 73.238 | 5 | 15.488 | gleich |
| core/R/217680@50 | 74844.0 | 74.846 | 5 | 15.488 | gleich |
| core/R/546000@1 | 162137.0 | 162.313 | 5 | 25.952 | gleich |
| core/R/546000@50 | 165558.0 | 165.558 | 5 | 25.952 | gleich |
| core/S/219600@1 | 60664.0 | 60.873 | 5 | 6.848 | gleich |
| core/S/219600@50 | 62703.0 | 62.715 | 5 | 6.848 | gleich |
| core/S/592592@1 | 147666.0 | 147.886 | 5 | 10.928 | gleich |
| core/S/592592@50 | 152082.0 | 152.091 | 5 | 10.928 | gleich |
| flash/rand32x8 | 83.0 | 122 | 50 | 32 | – |
| float/sigmoid | 3755.0 | 3.892 | 5 | 0 | gleich |
| float/tanh | 4016.0 | 4.034 | 5 | 0 | gleich |
| matvec/bit2/128x128 | 2860.0 | 3.467 | 5 | 640 | gleich |
| matvec/bit2/512x128 | 11441.0 | 13.732 | 5 | 2.176 | gleich |
| matvec/int8/128x128 | 1375.0 | 3.483 | 5 | 640 | gleich |
| matvec/int8/512x128 | 13844.0 | 13.863 | 5 | 2.176 | gleich |
| matvec/lut/128x128 | 1265.0 | 1.382 | 5 | 2.688 | gleich |
| matvec/lut/512x128 | 4473.0 | 6.087 | 5 | 4.224 | gleich |
| matvec/tern/128x128 | 1293.0 | 1.903 | 5 | 640 | gleich |
| matvec/tern/512x128 | 5150.0 | 7.439 | 5 | 2.176 | gleich |
| table/sigmoid | 885.0 | 1.104 | 5 | 0 | gleich |
| table/tanh | 885.0 | 1.014 | 5 | 0 | gleich |

## Hybrid-Vorversuch (Geschichte 4)

Partner-Kern G (200k), S1 Themenhälfte in Bit pro Zeichen, Mischer 243 Parameter, Arena Kern 4.160 B, mit Mischer 4.928 B.

| Variante | S1 Thema |
|---|---|
| Kern allein | 3.549 ± 0.047 (3) |
| PPM allein, 0.25 MB | 5.193 (1) |
| PPM allein, 1 MB | 5.037 (1) |
| Mischung, 0.25 MB | 3.274 ± 0.049 (3) |
| Mischung, 1 MB | 3.189 ± 0.034 (3) |

## Offene Messungen

- Gate 012: R und T0 mit mindestens 3 Seeds (FR-006)
- Gate 012: G und T0 mit mindestens 3 Seeds (FR-006)
- Gate 012: S und T0 mit mindestens 3 Seeds (FR-006)
- Gate 012: T1 und T0 mit mindestens 3 Seeds (FR-006)
- Gate 013: S3 nicht schlechter (Bewertungsbogen)
