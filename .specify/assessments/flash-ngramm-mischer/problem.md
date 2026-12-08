# Problem Definition: Flash-N-Gramm-Gedächtnis mit Mischer

- **Slug**: flash-ngramm-mischer
- **Created**: 2026-12-08
- **Inputs used**: intake.md | research.md

## Problem Statement

Der Sprachteil von UltraTiny muss mit rund 35 KB RAM und etwa 600 KB gemapptem Flash auskommen,
während rund 3,9 MB Flash außerhalb des gemappten Fensters ungenutzt bleiben (research.md, Data &
Constraints). Ob sich dieser freie Speicher in bessere Vorhersage für den *verbleibenden* freien Text
umsetzen lässt (Begrüßung, Abweisung, Kurzerklärungen, künftig Smalltalk), ist offen: Nach Spec 008
und 009 hängt die Faktenqualität nicht mehr am Netz, und für unser Regime gibt es keine einzige
Messung (research.md, Prior Art „Lücke“).

Das Problem ist also kein beobachteter Schmerz auf dem Board, sondern eine **ungeklärte
Architekturfrage für die Roadmap-Schritte 011–013**: Lohnt es sich, Sprachwissen aus den Gewichten in
eine große Flash-Tabelle zu verschieben, und woran würde man das messen?

## Affected Users & Stakeholders

- **Users**: Schülerin oder Schüler an der NodeMCU — sieht die frei geschriebenen Sätze (Begrüßung,
  Abweisung, Kurzerklärungen). Heute ohne nachgewiesenes Problem: S3 = 100 % (research.md, Users & Demand).
- **Stakeholders**: Projektinhaber — entscheidet die Kern-Architektur (Spec 011–013) und hält die
  Budgets (Constitution I, II, V). Schwester-Assessments `rekurrenter-kern` und `subbit-gewichte`
  hängen am selben Entscheid über Flash und Kern.

## Goals

- Vor Spec 013 belastbar wissen, ob ein Flash-Gedächtnis plus Mischer den künftigen Sprachkern bei
  gleichem RAM messbar verbessert, oder ob der Schritt gestrichen werden kann.
- Die Frage an einer Kennzahl entscheiden, die für das Produkt etwas bedeutet, nicht an einer, die
  der heutige Q&A-Transformer konstruktionsbedingt verfehlt (S1 = 13,3 Bit/Zeichen).
- Die Tempo-Kosten zufälliger Flash-Zugriffe auf dem Board kennen, bevor ein Format festgelegt wird.

## Non-Goals

- Faktenqualität (F1–F9) über das N-Gramm-Gedächtnis verbessern; Fakten kommen aus dem Wissens-Image.
- Den Modellkern auswählen; das ist `rekurrenter-kern` bzw. Spec 011/012.
- Mehr Parameter durch dichtere Gewichte; das ist `subbit-gewichte`.
- Andere Flash-Speicher (Product-Key-Speicher, kNN-LM, Flash-Experten); das ist `unbelegte-architekturen`.
- Ein neues Board oder externer Speicher.

## Success Metrics

- **S1** (Bit pro Zeichen, Themenhälfte) eines echten Sprachkerns mit Gedächtnis gegen denselben
  Kern ohne Gedächtnis, gleiche RAM-Arena, 3 Seeds, Gewinn größer als die Rauschschwelle aus
  `bench/suites/*/suite.toml` (baseline: unbekannt, ein Sprachkern existiert noch nicht; heutiger
  Q&A-Transformer 13,3 ist kein Vergleichswert).
- **S3** und **F5** auf frei geschriebenen Antworten nicht schlechter (baseline: S3 100 %, F5 37,7 %,
  `bench/results/baseline.md`).
- **T2** auf dem Board nicht schlechter als 5 % (Rauschschwelle T2) gegenüber dem Kern ohne
  Gedächtnis (baseline: 4,8 Zeichen/s heute; für den neuen Kern unbekannt).
- **R1** Arena unverändert innerhalb ≤ 35 KB mit ≥ 10 % Reserve (baseline: 35.504 B).
- Gemessene Zeit für 8 zufällige 32-B-Flash-Lesezugriffe pro Zeichen auf der NodeMCU
  (baseline: nie gemessen).

## Cost of Inaction

Gering. Die Faktenqualität entwickelt sich unabhängig davon über 009/010 weiter; der freie Text ist
heute grammatisch einwandfrei. Ohne Klärung bleibt Schritt 8 (Spec 013) ein Platzhalter auf
Grundlage einer ungeprüften Analogie (Engram), und 3,9 MB Flash bleiben ungenutzt. Teuer würde
Nichtstun erst, wenn ein künftiger Sprachkern (012) beim freien Text sichtbar schwächelt und RAM
nicht mehr wachsen kann.

## Open Questions

- [NEEDS CLARIFICATION: Welche Produkt-Kennzahl soll steigen, wenn Spec 010 auch Definitionen aus dem
  Wörterbuch baut und das Netz nur noch Begrüßung, Smalltalk und Abweisung schreibt?]
- [NEEDS CLARIFICATION: Gibt es deutschen Fließtext zum Thema mit klarer Lizenz, oder bleibt der
  Korpus synthetisch (~1 MB Vorlagen)?]
- [NEEDS CLARIFICATION: Gilt eine Zähl- oder Embedding-Tabelle außerhalb des gemappten Fensters als
  „Gewichte“ nach Constitution II (Amendment nötig)?]
- Welcher Kern ist der Partner des Mischers (offen bis `rekurrenter-kern` / Spec 011)?
