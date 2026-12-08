# Problem Definition: Rekurrenter Kern statt Transformer

- **Slug**: rekurrenter-kern
- **Created**: 2026-12-08
- **Inputs used**: intake.md, research.md

## Problem Statement

Der neuronale Teil von UltraTiny belegt auf der NodeMCU 84 % der RAM-Arena (29.952 von 35.520 B) für
einen Kontextspeicher. Der Kontext ist dabei auf 104 Zeichen und Fragen auf 70 Zeichen begrenzt, und
das Netz erreicht nur 4,8 statt der verlangten 5 Zeichen/s. Seit Fakten aus der Wissenstabelle kommen
(Spec 008/009), ist offen, ob dieser Speicher- und Tempo-Aufwand noch zur Aufgabe des Netzes passt
(Frageart wählen, Smalltalk, Abweisung). Ebenso offen ist, ob ein Kern ohne wachsenden Kontextspeicher
diese Aufgabe auf dem Board gleich gut erfüllt. Es fehlen Messungen im eigenen Regime, die das
entscheiden: unter 1M Parameter, deutsch, zeichenweise, int8, ohne FPU.

## Affected Users & Stakeholders

- **Users**:
  - Projektinhaber und Entwickler: Sie wollen die Roadmap 011–013 starten, ohne auf einer unbelegten
    Annahme („Arbeitshypothese minGRU“) zu bauen. — [research: ROADMAP Schritte 6–7]
  - Wer auf dem Board fragt (Demo, Lehrkraft, Schüler): Bei ihm kommen Antwortqualität (F1–F4),
    Tempo (T1/T2) und die Fragelänge an. Ein Bedarf an längeren Eingaben oder Gesprächen ist nicht belegt.
    — [NEEDS CLARIFICATION: Gespräche über mehrere Runden gewünscht?]
- **Stakeholders**:
  - Projektinhaber: entscheidet über die Roadmap und Budget-Änderungen.
  - Constitution: Principle I (Budgets), II (Ganzzahl, kein Heap), III (Parität), V (Komplexität nur mit
    Messung) setzen die Grenzen für jede Antwort.
  - Schwester-Vorgänge `flash-ngramm-mischer` (Mischer, Flash-Gedächtnis), `subbit-gewichte` (ternär) und
    `unbelegte-architekturen`: Sie hängen davon ab, welcher dichte Kern gilt.

## Goals

- Belastbar entscheiden, welcher dichte Kern (Transformer bleibt oder ein rekurrenter Kern mit
  Vektorzustand) den Sprachteil auf dem Board trägt. Grundlage sind eigene Messungen, keine
  Literatur-Extrapolation.
- Die Entscheidung misst die Aufgabe, die das Netz nach 008/009/010 tatsächlich hat (Frageart,
  Abweisung, Smalltalk), nicht nur Fließtext-Kennzahlen.
- RAM-Reserve auf dem Board schaffen, falls ein Kern das ohne Qualitätsverlust erlaubt.
- Das Tempo-Ziel der Constitution (≥ 5 Zeichen/s) wieder sicher halten.

## Non-Goals

- Fakten im Netz speichern oder den Wissenspfad (UTKI, Lexikon) ändern.
- Ternäre oder Sub-Bit-Gewichte: gehört zu `subbit-gewichte`.
- Flash-N-Gramm-Gedächtnis, PPM/Kompressions-Hybrid, Mischer: gehört zu `flash-ngramm-mischer`.
- Unbelegte Architekturen (Tsetlin, Logikgatter, HDC, Hopfield …): gehört zu `unbelegte-architekturen`.
- Kerne mit Matrixzustand (RWKV-5/6/7 mit großem Head, mLSTM): Sie passen laut Recherche nicht in die
  Arena; sie kommen nur in Frage, wenn ein Versuch kleine Heads belegt.
- Neue Hardware, Budget-Erhöhungen.

## Success Metrics

- Aufgabenqualität des Kerns gegen den Transformer bei gleichem Flash-Budget, 3 Seeds, über der
  Rauschschwelle: F1, F3, F4 (Variante A) auf Chemie und Schach.
  (Baseline: Schach 4×128 A F1 70,7 %, F3 85,7 %, F4 17,1 %; Chemie: wartet auf die Spark-Läufe von 009)
- R1 Arena-Spitze. (Baseline: 35.504 B von 35.840 B erlaubt; Ziel: deutlich darunter, Größenordnung
  < 10 KB, wenn ein Vektorzustand reicht)
- R1 freier Heap nach dem Boot. (Baseline: 4.776–4.960 B)
- T2 Zeichen/s auf dem Board. (Baseline: 4,8; Constitution ≥ 5)
- T3 gleich T2, d. h. kein Tempoverlust mit wachsendem Kontext. (Baseline: T3 3,8 bei `chemie-nodemcu`)
- Maximale Fragelänge. (Baseline: 70 Zeichen)
- S1/S2 nur, wenn ein Modell auch auf Fließtext trainiert wird (qualitativ, Baseline: S1 13,3 bit/Zeichen,
  S2 0, beide beim heutigen Modell ohne Aussage).
- Parität PC/Board bitgenau (Constitution III), Pflicht, kein Zielwert.

## Cost of Inaction

Der Transformer bleibt. Alle Budgets werden knapp gehalten (Arena 99 % des Erlaubten, ca. 5 KB
Heap), T2 liegt knapp unter 5 Zeichen/s. Spätere Features, die RAM brauchen (Spec 010, ein
Flash-Gedächtnis mit Puffern, mehr Lexikon), haben keinen Spielraum. Die Roadmap-Schritte 011/012
bleiben auf einer ungeprüften Hypothese stehen. Gewinnt in Spec 009 Variante B, kostet Nichtstun
wenig: Das Faktenproblem ist dann ohne Kern gelöst, und es geht nur noch um den Smalltalk-Teil.

## Open Questions

- [NEEDS CLARIFICATION: Ausgang A gegen B in Spec 009 (Chemie). Davon hängt ab, ob der Kern Frageart
  und Smalltalk trägt oder nur Smalltalk.]
- [NEEDS CLARIFICATION: Gespräche über mehrere Runden oder Fragen > 70 Zeichen ein Ziel? Nur dann zählt
  S2 als Erfolgsmaß.]
- [NEEDS CLARIFICATION: Welcher Abnehmer braucht frei werdende Arena (Spec 010, Flash-Gedächtnis aus
  `flash-ngramm-mischer`)?]
- [NEEDS CLARIFICATION: Stufenprofil auf der NodeMCU (Anteil attn am Tempo), bisher nur QEMU/ESP32.]
- [NEEDS CLARIFICATION: Hält minGRU/sLSTM bei 60K–600K Parametern mit dem Transformer mit? Das klärt
  nur ein Versuch.]
