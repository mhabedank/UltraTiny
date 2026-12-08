# Decision: Rekurrenter Kern statt Transformer

- **Slug**: rekurrenter-kern
- **Decided**: 2026-12-08
- **Verdict**: go, nur für das Kern-Labor (Option B). Den Einbau auf dem Board (Spec 012) entscheidet
  der Laborbericht.
- **Artifacts reviewed**: intake.md | research.md | problem.md | concept.md

## Scorecard

| Criterion | Rating | Justification |
|-----------|--------|---------------|
| Problem validity | adequate | KV-Speicher belegt 84 % der Arena (29.952 von 35.520 B), Heap ca. 5 KB, T2 4,8 < 5 Zeichen/s. Längerer Kontext hat aber heute keinen Abnehmer (research.md) |
| Evidence strength | adequate | Interne Zahlen gemessen und nachgerechnet (high). Die Kern-Literatur stammt nur aus Regimen ab 5M Parametern (medium/low). Für eine Labor-Entscheidung reicht das, für einen direkten Umbau nicht |
| Value vs. inaction | adequate | Nichtstun hält alle Budgets nur knapp und lässt 011/012 auf einer Hypothese stehen. Gewinnt in 009 Variante B, ist der Nutzen kleiner (problem.md) |
| Feasibility / appetite | strong | Option B mittel, ohne Format- und Paritätsarbeit. Option A (verschlankter Transformer) läuft billig als Referenz mit (concept.md) |
| Strategic fit | strong | Roadmap Schritt 6 sieht genau dieses Labor vor. Principle V verlangt Messung vor Komplexität, der offene Punkt der Roadmap nennt 011 als Lieferant dieser Messungen |
| Risk posture | adequate | Bekannt: Labor-Ergebnis überträgt sich vielleicht nicht auf den C-Kernel, die Kandidatenliste wächst, Chemie-Baseline hängt an den Spark-Läufen von 009. Gegenmittel: bitgenaue Ganzzahl-Simulation, feste Kandidatenliste, Schach als CPU-Testfall |

## Verdict & Rationale

**go für ein schmales Kern-Labor.** Der rekurrente Kern selbst ist nicht freigegeben. Entscheidend ist
der neue Befund aus dieser Bewertung: Der Hauptnutzen, den Recherche und Roadmap nennen („längerer
Kontext“, S2), hat seit 008/009 keinen Abnehmer mehr. Jede Frage ist ein eigener Durchlauf, das Netz
gibt nur wenige Zeichen aus, und T3 ist nicht einmal messbar. Übrig bleiben zwei echte Hebel. Erstens
etwa 25–28 KB Arena, die ein Vektorzustand freimachen würde. Zweitens ein gleichmäßiges Tempo (T3 = T2),
das bei kurzen Antworten wenig bringt. Gegen beide steht eine billige Alternative: einen kürzeren oder
schmaleren Transformer (Option A). Deshalb geht nur ein Labor in die Spezifikation, das rekurrente
Kerne und den verschlankten Transformer an der echten Aufgabe vergleicht (F1/F3/F4, Smalltalk,
Abweisung, Arena, µs pro Zeichen auf dem Board). Ein direkter Umbau (Option C) würde den ganzen
Formatwechsel auf eine einzelne Zahl aus einem 10× größeren Modell setzen und widerspräche Principle V.

Gegenüber Roadmap-Schritt 6 ist das Labor schmaler: Ternäre Gewichte bewertet `subbit-gewichte`,
den Kompressions-Hybrid `flash-ngramm-mischer`. Ob deren Versuche im selben Labor laufen, entscheidet
die Gruppe „Features“ mit den anderen Urteilen.

## If needs-clarification

- Entfällt (go). Die offenen Fragen sind unten mitgegeben. Keine davon blockiert den Start des Labors.

## If go: Handoff to `/speckit-specify`

- **Problem**: Der Transformer-Sprachteil belegt 84 % der RAM-Arena für einen Kontext, den die heutige
  Aufgabe (Frageart, Smalltalk, Abweisung, ein Durchlauf pro Frage) kaum nutzt. Ob ein rekurrenter
  Kern mit Vektorzustand oder ein verschlankter Transformer diese Aufgabe auf der NodeMCU gleich gut
  und mit weniger RAM erfüllt, ist im eigenen Regime ungemessen (unter 1M Parameter, deutsch,
  zeichenweise, int8, ohne FPU).
- **Chosen approach**: Roadmap Schritt 6 (Spec 011), auf den dichten Kern verkleinert. Der Laborbericht
  vergleicht auf dem PC: Transformer heute (4×128, ctx 104), verschlankter Transformer (kürzerer Kontext
  und/oder schmaler) sowie rekurrente Kerne mit Vektorzustand (minGRU/minLSTM, sLSTM, RWKV-4-artig).
  Größen etwa 60K/200K/600K Parameter, int8 mit simulierter Ganzzahl-Arithmetik (Sigmoid/Tanh als
  Tabelle), 3 Seeds, Rauschschwelle aus Spec 007. Auf dem Board läuft eine Mikrobenchmark-Firmware:
  Stufenprofil des heutigen Transformers auf der NodeMCU und ein rekurrenter Schritt in µs pro Zeichen.
  Ergebnis: eine Empfehlung, ob Spec 012 startet, mit welchem Kern und mit welcher Arena, oder dass
  Option A genügt.
- **In scope / out of scope**: In: PC-Vergleich an Aufgaben-Kennzahlen, Arena-Rechnung je Kern,
  Board-Mikrobenchmarks, Laborbericht mit Empfehlung, Schach als Thema für CPU-Läufe, Chemie auf dem
  Spark. Out: neues Modellformat, Produkt-Kernel in C, Board-Firmware mit neuem Kern (Spec 012),
  ternäre/Sub-Bit-Gewichte (`subbit-gewichte`), Flash-N-Gramm/PPM/Mischer (`flash-ngramm-mischer`),
  unbelegte Architekturen (`unbelegte-architekturen`), Kerne mit vollem Matrixzustand,
  Änderungen am Wissenspfad, Budget-Erhöhungen.
- **Success metrics**: Je Kern und Größe: F1/F3/F4 (Variante A) auf Schach und Chemie gegen die
  Transformer-Baseline (Schach 4×128 A: F1 70,7 %, F3 85,7 %, F4 17,1 %); Arena-Spitze (heute
  35.504 B); auf dem Board µs pro Zeichen und daraus T2 (heute 4,8, Ziel ≥ 5) sowie T3 = T2; maximale
  Fragelänge (heute 70 Zeichen). S1/S2 nur bei Modellen, die auch Fließtext sehen. Ein Kern gilt als
  besser, wenn er über der Rauschschwelle liegt, bei gleichem Flash-Budget.
- **Carried-forward open questions**:
  - Ausgang A gegen B in Spec 009 für Chemie: Trägt der Kern Frageart und Smalltalk oder nur Smalltalk?
    Das Labor misst beide Fälle, die Gewichtung folgt aus 009.
  - Sind Mehrrunden-Gespräche oder Fragen über 70 Zeichen ein Ziel? Wenn ja, wird S2 Pflicht-Kennzahl.
  - Wer braucht die frei werdende Arena (Spec 010, Flash-Gedächtnis aus `flash-ngramm-mischer`)?
  - Stufenprofil auf der NodeMCU: Wie groß ist der Attention-Anteil wirklich (bisher nur QEMU/ESP32 38 %
    und T2/T3)?
  - Läuft das Labor zusammen mit den Versuchen aus `subbit-gewichte` und `flash-ngramm-mischer` als
    eine Spec 011 oder getrennt? Entscheidet „Features“.
