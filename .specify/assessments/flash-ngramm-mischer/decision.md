# Decision: Flash-N-Gramm-Gedächtnis mit Mischer

- **Slug**: flash-ngramm-mischer
- **Decided**: 2026-12-08
- **Verdict**: go (als Messversuch in Spec 011; Spec 013 nur nach bestandenem Gate)
- **Artifacts reviewed**: intake.md | research.md | problem.md | concept.md

## Scorecard

| Criterion | Rating | Justification |
|-----------|--------|---------------|
| Problem validity | adequate | Echte, offene Architekturfrage für Roadmap-Schritte 011–013; kein beobachteter Schmerz auf dem Board, S3 = 100 % (problem.md) |
| Evidence strength | adequate | Mechanik extern gut belegt (04 §4 high, 3-0), eigene Randbedingungen aus dem Repo gesichert (Flash-Layout, Korpus, S1-Baseline); Übertragung auf MCU ungemessen, genau das soll der Versuch klären (research.md) |
| Value vs. inaction | adequate | Nichtstun kostet heute wenig; ohne Klärung bleibt Spec 013 auf einer ungeprüften Engram-Analogie (problem.md, Cost of Inaction) |
| Feasibility / appetite | strong | Option A ist small und hängt sich an den in Schritt 6 schon geplanten Vorversuch und Flash-Mikrobenchmark (concept.md) |
| Strategic fit | adequate | Constitution V verlangt Messung vor Komplexität, das erfüllt A; Nutzen trifft aber den freien Text, den 009/010 schrumpfen lassen (research.md, Evidence Against) |
| Risk posture | adequate | Hauptrisiken benannt: S1-Scheinerfolg am Q&A-Transformer (durch Messung am 011-Kern vermieden), synthetischer Korpus, Constitution II (erst bei 013 relevant) |

## Verdict & Rationale

**go, aber eng geschnitten.** Kein eigenes Feature und keine Board-Implementierung jetzt: Das
Flash-N-Gramm-Gedächtnis wird als klar umrissener Messversuch in **Spec 011 (Kern-Labor)** aufgenommen,
mit einem vorab festgelegten Gate für Spec 013. Ausschlaggebend: Der Versuch ist billig, die Roadmap
sieht ihn schon vor, und er beantwortet die einzige Frage, an der Schritt 8 hängt. Spec 013 direkt
zu bauen (Option B) wäre verfrüht: Der heutige Q&A-Transformer hat S1 = 13,3 Bit/Zeichen und würde
jeden Gewinn übertreiben, und die Faktenqualität hängt nicht mehr am Netz. Ganz streichen (Option C)
verschenkt die einzige geprüfte Idee, die das Flash:RAM-Verhältnis von 100:1 nutzt.

Nebenbefund zur Aufnahme: Die Sorge, zufällige Flash-Zugriffe könnten mehr kosten als sie sparen,
ist für den heutigen Kern nach Überschlag unkritisch (256 B zusätzlich gegenüber ~601 KB, die pro
Zeichen ohnehin gelesen werden). Sie wird erst bei einem kleinen rekurrenten Kern relevant und muss
dort gemessen werden.

## If needs-clarification

- **Blocking questions**: —
- **Revisit stage**: —

## If go — Handoff to `/speckit-specify`

Ziel-Spec: **Spec 011 Kern-Labor** (Roadmap Schritt 6), als Teilversuch „Flash-Gedächtnis“. Keine
eigene Spec-Nummer. Hängt mit `rekurrenter-kern` zusammen (der Partner-Kern kommt von dort); falls
auch jenes Assessment in 011 mündet, beide Übergaben in dieselbe Spec.

- **Problem**: Ob sich ~3,9 MB freies Flash außerhalb des gemappten Fensters in bessere
  Sprachvorhersage eines kleinen Kerns umsetzen lassen, ist für unser Regime ungemessen; Spec 013
  hängt davon ab.
- **Chosen approach**: Option A aus `concept.md`. (1) PC: Kandidaten-Kern aus 011 mit und ohne
  N-Gramm/PPM-Vorhersage aus dem Thema-Korpus, gemischt über ein Gate mit < 1.000 Parametern aus
  Zähl-Merkmalen; gleiche Arena; reines N-Gramm/PPM als Untergrenze; Tabellengröße als Variable
  (z. B. 0,25 / 1 / 2 MB). (2) Board: Mikrobenchmark für zufällige 32-B-`flashRead`-Zugriffe
  außerhalb von 0x000000–0x0FFFFF (8 Zeilen pro Zeichen). (3) Laborbericht mit Empfehlung „013 bauen“
  oder „Schritt 8 streichen“.
- **In scope**: PC-Versuch, Board-Mikrobenchmark, Gate-Empfehlung. **Out of scope**: Board-Format,
  Firmware- und Paritätscode für das Gedächtnis, Constitution-Amendment zu II, Faktenkennzahlen
  F1–F9, Kernauswahl (`rekurrenter-kern`), Sub-Bit-Gewichte (`subbit-gewichte`),
  Product-Key-Speicher/kNN-LM (`unbelegte-architekturen`), PAQ-artiges Vielmodell-Mixing.
- **Success metrics / Gate für Spec 013**: S1 (Themenhälfte) des Kerns mit Gedächtnis sinkt über
  die Rauschschwelle, 3 Seeds, gleiche Arena (R1 ≤ 35 KB, ≥ 10 % Reserve); der Gewinn wächst mit der
  Tabellengröße; gemessene Flash-Zugriffe < 5 % der Zeit pro Zeichen; S3 und F5 nicht schlechter.
  Den S1-Wert des heutigen Q&A-Transformers (13,3) nicht als Vergleich verwenden.
- **Carried-forward open questions**:
  - Welche Produktkennzahl soll steigen, wenn Spec 010 auch Definitionen aus dem Wörterbuch baut?
  - Gibt es deutschen Themen-Fließtext mit klarer Lizenz, oder bleibt der Korpus synthetisch (~1 MB)?
  - Gilt eine Tabelle außerhalb des gemappten Fensters als „Gewichte“ nach Constitution II? (erst für 013)
  - Welcher Kern ist der Partner (aus `rekurrenter-kern` / 011)?
