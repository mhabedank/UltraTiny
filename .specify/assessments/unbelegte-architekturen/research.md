# Idea Research: Bisher unbelegte Architektur-Richtungen sichten

- **Slug**: unbelegte-architekturen
- **Created**: 2026-12-08
- **Evidence confidence (overall)**: low (für die Kandidaten selbst); medium (für den Ist-Stand im Repo)

Grundlage: `research/2026-11-architektur/` (Berichte und `raw/*.json`), `specs/ROADMAP.md`,
`.specify/memory/constitution.md`, `specs/009-fragen-verstehen/` (research, measurements),
`runtime/src/console.c`, dazu vier gezielte Web-Suchen (nur Treffer-Auszüge, keine Seite abgerufen).

## Was „unbelegt“ in der Recherche bedeutet

- Die 14 Richtungen sind nicht „ohne Literatur“, sondern **nicht geprüft**: Jeder Lauf hat
  87–109 Aussagen extrahiert, aber nur 25 gegengeprüft; 8–10 pro Lauf fielen aus Budgetgründen weg
  (`budgetDropped`). Für Logikgatter-Netze (arXiv 2210.08277, 2508.06097, 2410.11112),
  Product-Key-/Memory-Layer (1907.05242, 2412.09764), kNN-LM (1911.00172) und Tsetlin/Tiny-NLU
  (2609.23742, 2502.05640) lagen Quellen vor, ihre Aussagen kamen nur nicht in die Prüfung.
  — [source: `research/2026-11-architektur/raw/0[1-4]-*.json`, Felder `stats`, `sources`] (confidence: high)
- Widerlegt wurde aus dieser Liste nur eine Teilaussage: HDC als assoziativer Faktenspeicher
  skaliert nicht besser als Bloom-Filter (0-3). — [source: `raw/03-baukasten-potenzial.json`, `refuted`] (confidence: high)

## Users & Demand

- Einziger Nutzer ist der Projektinhaber; Auslöser ist die Neubewertung vor 011–013, kein Fehler
  oder Messwert, der eine dieser Richtungen verlangt. — [source: `intake.md`] (confidence: high)
- Der heutige Engpass liegt bei der **Ansichtswahl für ungesehene Formulierungen**, nicht bei
  Größe oder Tempo: Klassifikator B erreicht 97,2 % auf `val`, aber nur 62 % (Chemie) bzw. 68 %
  (Schach) auf zurückgehaltenen Frage-Familien; SC-006 (Schach ≥ 85 %) ist mit beiden Designs
  verfehlt (70,7 %). Das Messprotokoll nennt als Ursache fehlende Frageformen, nicht die Bauart.
  — [source: `specs/009-fragen-verstehen/measurements.md`] (confidence: high)
- Für das Zeichenmodell gibt es keinen gemessenen Bedarf an einer Exotenarchitektur: Die Roadmap
  hat den Kern-Vergleich (011) schon auf minGRU/sLSTM/RWKV ausgerichtet. — [source: `specs/ROADMAP.md` Schritt 6] (confidence: high)

## Prior Art

Eingeteilt danach, wofür der Kandidat in UltraTiny überhaupt taugen könnte.

### A. Frageart-Klassifikation (Spec 009, Design B)

- **Tsetlin-Maschine**: In 009 als Alternative erwogen und verworfen („no verified result for this
  task“); steht im Ideenspeicher. Web: Text-Kategorisierung mit Tsetlin seit 2018 belegt; auf MCUs
  (STM32F746) 5–5700× schneller/sparsamer als BNNs (REDRESS), Kompression bis 87,5 % bei ≤ 3,4
  Punkten Verlust (ETHEREAL). Keine Quelle zu Absichtserkennung oder deutschem Text gefunden.
  — [source: `specs/009-fragen-verstehen/research.md` R8; Web-Suche, Auszüge] (confidence: low)
- Der Vergleichsmaßstab ist niedrig zu schlagen: Der heutige fastText-artige Klassifikator braucht
  13,7 KB Flash, ~350 B RAM, nur Ganzzahlen, und ist bitgenau zur Python-Referenz.
  — [source: `measurements.md` „Design B classifier“] (confidence: high)
- **Logikgatter-/LUT-Netze (difflogic)**: Bildklassifikation belegt (MNIST > 1 Mio. Bilder/s auf
  einem CPU-Kern), interpretierbare Varianten auf 20 Klassifikationsaufgaben gleichauf mit NNs;
  rekurrente Variante auf WMT-Übersetzung als Vorstufe zu Sprachmodellen. Keine Zahlen zu
  Text-Klassifikation oder MCU gefunden. — [source: Web-Suche, Auszüge] (confidence: low)
- **HDC als unscharfer Index**: in 009 zurückgestellt, „solange das Lexikon SC-004 nicht verfehlt“;
  das Lexikon erreicht 97,0 % (Ziel 95 %). — [source: `research.md` R1, `measurements.md`] (confidence: high)

### B. Ausgabe und Dekodierung

- **Grammatik-beschränkte Ausgabe**: Pfad A dekodiert nach `<fn>` per argmax über das ganze
  Vokabular; es wird nicht auf gültige Ansichts-Buchstaben oder zur Ansicht passende
  Platzhalter-Klassen eingeschränkt (nur `<fn>` wird in Design B maskiert).
  — [source: `runtime/src/console.c` `generate_step`] (confidence: high)
- Web: Beschränkung beseitigt Formatfehler kleiner Modelle zuverlässig, kann aber die inhaltliche
  Genauigkeit senken („Constraint Tax“, 91,5 % → 48,0 % in einem Fall); dynamisch beschnittene
  Grammatiken für Intent/Slot auf Edge-Geräten senken Halluzinationen. Alle Arbeiten 0,6B+
  Parameter. — [source: Web-Suche, arXiv 2609.23742, 2605.26128, EMNLP 2025.858; Auszüge] (confidence: low)
- Wie oft Pfad A heute einen **ungültigen** Buchstaben oder eine falsche Platzhalter-Klasse
  ausgibt, ist nicht gemessen. — ASSUMPTION: eher selten, da Schach-Fehler überwiegend gültige,
  aber falsche Ansichten oder Abweisungen sind (`measurements.md`, „Remaining misses“). (confidence: low)
- **Deutsche Antworten aus Grammatiken**: gehört zu Spec 010 (Antworten bauen), dort schon als
  „selbst messen“ vermerkt. — [source: `ROADMAP.md` Schritt 5] (confidence: high)

### C. Sprachmodell-Kern (Zeichenmodell)

- **Liquid/CfC, Reservoir (ESN), Hopfield**: rekurrente bzw. assoziative Modelle ohne geprüfte
  Zahl für Zeichen-LMs; fachlich Teil des Kern-Vergleichs → berührt **`rekurrenter-kern`**.
  — [source: `04-architekturen.md` Vorbehalte 2] (confidence: medium)
- **HDC-Sprachmodelle**: keine geprüfte Aussage; der einzige geprüfte HDC-Befund (Faktenspeicher)
  ist negativ. — [source: `raw/03`, `refuted`] (confidence: medium)
- **Logikgatter-/LUT-Netze als Sprachkern**: multiplikationsfrei, passt zum Chip ohne FPU; berührt
  **`subbit-gewichte`** (ternär/2 Bit, gleiche Motivation). — ASSUMPTION (confidence: low)
- **Frühes Abbrechen**: Einzige Zeichenmodell-Quelle (Tiny-Shakespeare, 2026) misst auf einem M1;
  Gewinn verschwindet dort bei Batch 1. Bei nur 4 Schichten und Antworten, die seit 009 aus dem
  Wissens-Image kommen, bleibt wenig zu sparen. — [source: Web-Suche, arXiv 2605.05222; `ROADMAP.md`] (confidence: low)
- **Product-Key-Speicher, Experten aus dem Flash, kNN-LM**: alles „große Tabelle im Flash, wenige
  Zeilen pro Zeichen“ → fachlich derselbe Vorgang wie **`flash-ngramm-mischer`** (Spec 013).
  — [source: `04-architekturen.md` §6, Vorbehalte 2] (confidence: medium)

### D. Keine Architekturen

- **Absichtserkennung auf MCUs, fallbasiertes Schließen, Methoden zum Domänenschema** stehen in
  der Liste, sind aber Wissens-/Methodenfragen. Absichtserkennung und Schema sind mit 008/009
  praktisch beantwortet (Schema-Dateien unter `topics/`, Klassifikator B); fallbasiertes Schließen
  hat keinen erkennbaren Einsatz. — [source: `ROADMAP.md` Schritte 3–4] (confidence: medium)

## Market & Context

- Kosten des Nichtstuns: gering. Kein laufender Schritt hängt an diesen Richtungen; 011 bis 013 sind
  auf belegte Kandidaten geplant. — [source: `ROADMAP.md`] (confidence: high)
- Forschungslücke: Für keinen Kandidaten fand sich eine Messung im Regime < 1 M Parameter, ohne
  FPU, ~35 KB RAM. Ein eigener Kleinversuch wäre neu, aber auch der einzige Weg zu einem Beleg.
  — [source: README „Wichtigste Einschränkung“; Web-Suchen] (confidence: medium)

## Data & Constraints

- RAM-Arena 35.504 von 35.840 B belegt (336 B frei) beim 4×128-Modell; ein zusätzlicher
  Klassifikator muss außerhalb der Arena mit wenigen hundert Byte RAM auskommen.
  — [source: `specs/009-fragen-verstehen/research.md`, `plan.md`] (confidence: high)
- Constitution II: Gewichte ≤ 8 Bit, keine Heap-Allokation, Ganzzahl bevorzugt; V: neue Bauarten
  nur mit Messung. III: jede Änderung an Rechenweg oder Dekodierung braucht Paritätstests.
  — [source: `.specify/memory/constitution.md`] (confidence: high)
- Testmengen für einen fairen Vergleich existieren: `val`, zurückgehaltene Frage-Familien,
  `robust.tsv`, `reverse.tsv`, Schach-Suite; Rauschschwelle und 3 Seeds laut Roadmap-Regel 5.
  — [source: `measurements.md`, `ROADMAP.md`] (confidence: high)

## Evidence Against the Idea

- **Kein Problem, das es löst.** Der gemessene Engpass (Generalisierung auf neue Frageformen) ist
  ein Daten-/Formenproblem; ein anderer Klassifikator-Typ lernt aus denselben Formen nicht mehr.
  — [source: `measurements.md` Schach] (confidence: medium)
- **Hohe Messlatte, kleines Gewinnfenster.** 13,7 KB, Ganzzahlen, 97,2 % auf `val`: Tsetlin oder
  Logikgatter können höchstens bei Größe/Tempo gewinnen, und beides ist heute kein Engpass.
  — [source: `measurements.md`] (confidence: medium)
- **Breite ohne Fokus.** 14 heterogene Richtungen, davon gehören 5–6 fachlich in die drei
  Parallel-Vorgänge und 3–4 sind gar keine Architekturen. Als ein Vorgang ist das nicht
  bewertbar. — [source: diese Sichtung] (confidence: high)
- **Externe Belege bleiben dünn.** Auch die Folgesuche liefert für keinen Kandidaten eine Zahl im
  Zielregime; die gefundenen Grammatik-Arbeiten zeigen sogar mögliche Genauigkeitsverluste.
  — [source: Web-Suchen] (confidence: low)
- **Constitution V** verlangt, mit der kleinsten Bauart zu beginnen, die das Ziel erreicht; eine
  zusätzliche Klassifikator- oder Kernvariante ohne gemessenen Bedarf widerspricht dem.

## Gaps & Open Questions

- [NEEDS CLARIFICATION: Aufgabe – Frageart-Klassifikation oder Zeichenmodell? Laut Sichtung gehören
  die Kern-Kandidaten zu `rekurrenter-kern`/`subbit-gewichte`/`flash-ngramm-mischer`; übrig bleiben
  Klassifikation (Tsetlin, Logikgatter) und Dekodierung (Grammatik).]
- [NEEDS CLARIFICATION: Wie oft gibt Pfad A heute einen ungültigen Ansichts-Buchstaben oder eine
  unpassende Platzhalter-Klasse aus? Ohne diese Zahl ist der Nutzen einer Beschränkung unbekannt;
  sie lässt sich aus vorhandenen Bench-Läufen auszählen.]
- [NEEDS CLARIFICATION: Folgerecherche oder CPU-Kleinversuch? Die Web-Suche zeigt, dass Literatur
  keine Zahl im Zielregime liefern wird; ein Tsetlin-Klassifikator auf den 009-Daten wäre ein
  Versuch von Stunden auf der CPU.]
- Ob Spec 009 (Spark-Läufe, Wahl A/B) erst abgeschlossen sein sollte, bevor ein dritter
  Klassifikator-Typ verglichen wird.

## Sources

- `research/2026-11-architektur/README.md`, `0[1-4]-*.md`, `raw/0[1-4]-*.json` (Repo)
- `specs/ROADMAP.md`, `.specify/memory/constitution.md`, `specs/009-fragen-verstehen/{research,measurements,plan}.md`, `runtime/src/console.c` (Repo)
- Web-Suche (Trefferauszüge, Seiten nicht abgerufen; Hosts nicht auf der Allowlist → `[UNVERIFIED — fetch skipped]`):
  - https://arxiv.org/pdf/2502.05640 (host: arxiv.org, policy: auto-refused / snippet only)
  - https://www.academia.edu/109366014/REDRESS_Generating_Compressed_Models_for_Edge_Inference_Using_Tsetlin_Machines (host: www.academia.edu, snippet only)
  - https://arxiv.org/pdf/1809.04547v2.pdf (host: arxiv.org, snippet only)
  - https://arxiv.org/pdf/2210.08277 (host: arxiv.org, snippet only)
  - https://arxiv.org/html/2508.06097v1 (host: arxiv.org, snippet only)
  - https://arxiv.org/html/2407.04168v1 (host: arxiv.org, snippet only)
  - https://arxiv.org/pdf/2605.05222 (host: arxiv.org, snippet only)
  - https://arxiv.org/pdf/2207.07061 (host: arxiv.org, snippet only)
  - https://arxiv.org/pdf/2609.23742 (host: arxiv.org, snippet only)
  - https://arxiv.org/pdf/2605.26128 (host: arxiv.org, snippet only)
  - https://aclanthology.org/anthology-files/pdf/emnlp/2025.emnlp-main.858.pdf (host: aclanthology.org, snippet only)
  - https://arxiv.org/html/2502.14969v2 (host: arxiv.org, snippet only)
