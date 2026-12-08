# Idea Research: Rekurrenter Kern statt Transformer

- **Slug**: rekurrenter-kern
- **Created**: 2026-12-08
- **Evidence confidence (overall)**: medium. Interne Messwerte und Code sind belastbar (high). Ob die
  Literatur auf 0,6M Parameter, deutsch, zeichenweise, int8 und ohne FPU übertragbar ist, belegt
  keine Quelle (low).

Neue Web-Abrufe gab es in diesem Schritt nicht. Die externen Befunde stammen aus der geprüften
Recherche `research/2026-11-architektur/` (jede Aussage dort von drei Agenten gegengeprüft); diese
Datei zitiert sie mit Bericht und Befundnummer.

## Users & Demand

- Nutzer ist der Projektinhaber, Ziel ist ein Proof of Concept auf der NodeMCU. Die Anfrage zielt auf
  eine neue Bewertung der Recherche, nicht auf eine beobachtete Not mit dem heutigen Kern.
  — [source: intake.md] (confidence: high)
- Die Roadmap hat den Kernwechsel bereits als Schritte 6 und 7 eingeplant (Spec 011 Kern-Labor, Spec 012
  „Arbeitshypothese minGRU“). Begründung dort: Kontext nicht mehr auf 104 Zeichen begrenzt (S2), T3 so
  schnell wie T2, weniger RAM. — [source: specs/ROADMAP.md, Schritte 6–7] (confidence: high)
- **Beobachtete Nutzung des Kontexts heute:** Jede Frage ist ein eigener Durchlauf
  `<bos> Frage <sep> Antwort <eos>`. Es gibt kein Gespräch über mehrere Runden. Die Frage darf höchstens
  104 − 2 − 32 = 70 Zeichen lang sein (`UT_ANSWER_RESERVE 32`). — [source: runtime/src/console.c:49–57,
  runtime/include/utiny_console.h:21, training/src/ultratiny/datagen.py:8] (confidence: high)
- **Benchmark zeigt keinen Kontext-Engpass:** T3 (Tempo bei vollem Kontext) war bei `nodemcu` „nicht
  gemessen“, weil die kurzen Antworten auch bei den 10 längsten Fragen nie 90 % des Kontexts erreichen.
  — [source: specs/007-benchmark-kpi-bericht/measurements.md, Board-Lauf] (confidence: high)
- **Früher war der Kontext ein Engpass:** Bei Spec 005 fielen 464 Lehrplan-Fragen mit langen Antworten
  (Median 111 Zeichen) heraus, weil sie nicht in 104 Zeichen passten. Seit 006/008 kommen lange Antworten
  aus dem Wissens-Image, nicht mehr vom Netz. — [source: specs/005-nodemcu-port/measurements.md;
  specs/ROADMAP.md Schritt 3] (confidence: high)
- Ob Gespräche über mehrere Runden („und Kalium?“) gewünscht sind, steht nirgends.
  — [ASSUMPTION; NEEDS CLARIFICATION unten] (confidence: low)

## Prior Art

### Intern

- Kein rekurrenter Kern im Repo, kein früherer Versuch. Treffer für „gru“ im Code sind „Gruppe“.
  — [source: grep über training/, runtime/; git log] (confidence: high)
- **Die Rolle des Netzes ist geschrumpft.** Seit 008/009 kommen Fakten aus dem Wissens-Image UTKI. Das
  Lexikon findet Objekte (97,0 % der Tippfehler- und Beugungsfälle ohne Netz). Variante A: das
  Sprachmodell schreibt nur `<fn>`, die Ansicht und Platzhalter. Variante B: ein eigener
  Ganzzahl-Klassifikator mit 13,7 KB wählt die Ansicht. Ab Spec 010 soll das Sprachmodell „nur noch
  Begrüßung, Smalltalk und Abweisung“ machen.
  — [source: specs/009-fragen-verstehen/measurements.md; specs/ROADMAP.md Schritte 4–5] (confidence: high)
- **Variante B macht die Ansichtswahl schon ohne Transformer, fast gleich gut:** Schach F1 68,3 % (B,
  12,8 KB) gegen 70,7 % (A, 4×128-Transformer, 602 KB), F2 2,4 % gegen 7,3 %, F3 100 % gegen 85,7 %. Die
  Entscheidung A gegen B für Chemie steht noch aus (Spark-Läufe mit 3 Seeds offen).
  — [source: specs/009-fragen-verstehen/measurements.md, Tabelle Chess] (confidence: high für Schach,
  für Chemie offen)
- **S1 und S2 sagen beim heutigen Modell nichts:** S1 13,3–13,5 bit/Zeichen (gleichverteilt wären
  6,4), S2 = 0. Das Modell kennt nur Frage-Antwort-Paare, nie Fließtext. Laut Spec 007 werden beide Werte
  „erst für die Sprachmodell-Kerne der Specs 011–013 aussagekräftig“.
  — [source: specs/007-benchmark-kpi-bericht/measurements.md, „Observation: S1 and S2“;
  bench/results/baseline.md] (confidence: high)

### Extern (aus der geprüften Recherche)

- minGRU/minLSTM erreichen im zeichenweisen Sprachmodell (Shakespeare, 3 Schichten, d = 384, ca. 5M
  Parameter) dieselbe Test-Loss wie ein Transformer: 1,548 bzw. 1,555 gegen 1,547 (Mamba 1,575). Die Gates
  hängen nur von x_t ab, der Zustand bei 4×128 umfasst etwa 512 Werte, Sigmoid geht als Ganzzahl-Tabelle.
  Einschränkungen: ein kleiner Datensatz, keine Seeds, etwa 10× größer als UltraTiny, State-Tracking
  schwächer. — [source: 04 §1, arxiv.org/abs/2410.01201] (confidence: medium)
- RWKV-4 hat einen Vektorzustand, 1,178 bpc auf enwik8 gegen 1,137 beim Transformer, aber bei ca. 40M
  Parametern. Der Matrixzustand von RWKV-7 (Head 64) läge bei 4×128 bei etwa 32 KB int8 und passt nicht.
  — [source: 04 §2] (confidence: high für die Zustandsgröße, die Größe haben die Prüfagenten selbst
  überschlagen)
- xLSTM ist bei ca. 400M Parametern führend. sLSTM hat einen Vektorzustand und passt, mLSTM nicht. Die
  exponentiellen Gates mit laufendem Maximum sind ohne FPU unhandlich. Unter 125M Parametern gibt es keine
  Ergebnisse. — [source: 04 §3] (confidence: medium)
- Bei ca. 60K Parametern schlägt ein gegateter diagonaler SSM-Block auf zeichenweisem TinyStories die
  Transformer-Formen um mehr als 20 %. rwkv.cpp liefert ein RWKV mit 660K Parametern und 256 Zeichen.
  MambaLite-Micro läuft in C auf ESP32-S3/STM32H7. — [source: 01 §1] (confidence: high für die
  Existenz, medium für die Übertragbarkeit)
- RWKV-Kompression (Low-Rank, Sparsity) bringt 3,4–5× weniger Speicher bei 1–1,5 Punkten Verlust, gemessen
  bei 100M+ Parametern. — [source: 04 §7] (confidence: medium)

## Market & Context

- Ein Ersatz ohne Kernwechsel ist belegt: KV-Cache auf 2 Bit (KIVI) bringt 3–4× Kontext im gleichen RAM.
  Die Daten stammen aber von Modellen ab 7B Parametern, und das Restfenster frisst bei 104 Zeichen viel
  davon auf. Die Roadmap führt das im Ideenspeicher („nur falls der Transformer bleibt“).
  — [source: 01 §2; specs/ROADMAP.md Ideenspeicher] (confidence: medium)
- Wer nichts ändert, behält den heutigen Stand. Er hält alle Budgets, aber knapp: Arena 35.504 B von
  35.840 B, freier Heap nach dem Boot 4.776–4.960 B, T2 4,8 Zeichen/s (Constitution: ≥ 5). T2 verfehlt
  das Ziel also schon heute leicht. — [source: bench/results/baseline.md;
  specs/005-nodemcu-port/measurements.md] (confidence: high)
- Externer Wettbewerb spielt keine Rolle (Proof of Concept). Wer in genau diesem Regime (MCU ohne FPU,
  unter 1M Parametern) mit einem rekurrenten Kern veröffentlicht hat, ist unbekannt.
  — [source: README Recherche, Einschränkung] (confidence: medium)

## Data & Constraints

- **Der RAM-Hebel ist groß und genau berechnet.** Nach `ut_arena_size()` belegen bei 4×128, MQA,
  head_dim 32 und ctx 104 die K/V-Puffer plus Skalen 29.952 B der 35.520 B Arena (84 %). Ein
  Vektorzustand mit 4 × 128 Werten bräuchte 1–2 KB (int16/int32). Ein rekurrenter Kern gleicher Breite
  würde also etwa 28 KB Arena frei machen, die Größe der Puffer für Aktivierungen bleibt.
  — [source: runtime/src/model.c:172–186, training/configs/chemie-009.toml; eigene Rechnung]
  (confidence: high für den KV-Anteil, medium für den Bedarf des neuen Kerns, solange kein Design
  vorliegt)
- **Der Tempo-Hebel ist klein.** Pro Zeichen wird jedes Gewicht einmal aus dem Flash gelesen. Rund 0,56M
  Multiplikationen stecken in Q/K/V/O und FFN, die Attention wächst mit der Position. Gemessen: T2
  4,8 Zeichen/s gegen T3 3,8 Zeichen/s bei vollem Kontext (`chemie-nodemcu`), also etwa 20 %
  Attention-Anteil am Ende des Kontexts. Ein Profil aus QEMU auf dem alten ESP32 nennt attn 38 %. Ein
  rekurrenter Kern mit gleich vielen Parametern spart höchstens diesen Anteil. Vor allem gleicht er T3 an
  T2 an; dass T2 deutlich steigt, ist nicht zu erwarten.
  — [source: bench/results/baseline.md; specs/002-observability/measurements.md; eigene Rechnung]
  (confidence: medium, auf der NodeMCU gibt es kein Stufenprofil)
- **Formate und Regeln:** Ein neuer Kern braucht ein neues Modellformat (UTNY v4 mit Architektur-Feld),
  Exporter, Loader, Python-Referenz und Paritätsvektoren in derselben Änderung (Constitution III, IV,
  Quality Gates). Principle V verlangt Messungen für die zusätzliche Komplexität. Principle II verlangt
  Ganzzahl-Arithmetik ohne Heap, also Sigmoid/Tanh als Tabelle.
  — [source: .specify/memory/constitution.md] (confidence: high)
- **Training:** Das Training läuft per Parallel-Scan (minGRU) auf der CPU, echte Modelle auf dem Spark.
  Kleine Vorversuche auf der CPU dauern Minuten (Schach 4×128: 16 min).
  — [source: 04 §1; specs/009-fragen-verstehen/measurements.md] (confidence: high)
- **Messbarkeit:** S1 und S2 sind mit einem reinen Frage-Antwort-Modell nicht informativ (siehe oben).
  Wer einen Kernvergleich über S1/S2 will, muss auf Fließtext oder gemischtem Text trainieren. Das ist
  eine andere Aufgabe als die, die das Netz heute auf dem Board erfüllt.
  — [source: specs/007-benchmark-kpi-bericht/measurements.md] (confidence: high)

## Evidence Against the Idea

- **Der Hauptnutzen „längerer Kontext“ hat im heutigen Produkt keinen Abnehmer.** Ein Durchlauf pro
  Frage, Fragen ≤ 70 Zeichen, kurze Netz-Ausgaben (Variante A: `<fn>` + Ansicht + Platzhalter),
  T3 nicht einmal messbar. Fakten kommen aus dem Wissens-Image. — [source: siehe Users & Demand]
  (confidence: high)
- **Das Netz könnte für Fakten ganz wegfallen.** Variante B (12,8–13,7 KB Klassifikator) erreicht bei
  Schach fast die Qualität des 602-KB-Transformers. Gewinnt B auch bei Chemie, bleibt für den Sprachkern
  nur Smalltalk und Abweisung. Dann ist die Frage eher „wie klein darf der Smalltalk-Teil sein“ als
  „welcher Kern ersetzt den Transformer“. — [source: specs/009-fragen-verstehen/measurements.md]
  (confidence: medium, die Entscheidung für Chemie steht aus)
- **Kein Beleg im eigenen Regime.** Alle Kern-Vergleiche stammen von Modellen mit 5M bis 400M Parametern,
  englischen Daten und GPUs. Die minGRU-Zahl ist ein einzelner Lauf ohne Seeds. Bei sehr kleinen
  Modellen kostet die schwächere Zustandsverfolgung womöglich mehr. — [source: 04 §1, Vorbehalte 1]
  (confidence: high, dass die Lücke besteht)
- **Hoher Umbau für einen kleinen Tempo-Gewinn.** Ein neuer Kern bringt Format v4, einen C-Kernel,
  Parität, neues Training und eine neue Board-Messung. Das Tempo bei kurzen Antworten bleibt fast gleich,
  weil das Lesen der Gewichte dominiert. — [source: Data & Constraints] (confidence: medium)
- **Der RAM-Gewinn braucht erst einen Abnehmer.** Freie 28 KB Arena sind wertvoll (Heap heute nur ca. 5 KB
  frei). Welche geplante Funktion sie braucht, steht nirgends. Spec 010 (Antworten bauen) könnte RAM
  brauchen, belegt ist das nicht. — [ASSUMPTION] (confidence: low)

## Gaps & Open Questions

- [NEEDS CLARIFICATION: Hält minGRU/sLSTM bei 60K–600K Parametern, deutsch, zeichenweise, int8 mit dem
  Transformer mit, gemessen an der Aufgabe, die das Netz wirklich hat (Ansicht wählen nach Variante A,
  F1/F3/F4, und Smalltalk), nicht an S1 auf Fließtext? Keine Quelle beantwortet das; nur ein Versuch kann
  es.]
- [NEEDS CLARIFICATION: Ausgang des Vergleichs A gegen B in Spec 009 für Chemie. Gewinnt B, braucht der
  Faktenpfad den Sprachkern nicht mehr, und Nutzen und Zuschnitt dieser Idee verschieben sich.]
- [NEEDS CLARIFICATION: Sind Gespräche über mehrere Runden oder längere Eingaben (> 70 Zeichen) ein Ziel?
  Nur dann hat der längere Kontext (S2) einen Abnehmer.]
- [NEEDS CLARIFICATION: Gibt es einen Abnehmer für ca. 28 KB frei werdende Arena (z. B. Spec 010, mehr
  Lexikon im RAM, Puffer für ein Flash-Gedächtnis aus `flash-ngramm-mischer`)?]
- [NEEDS CLARIFICATION: Stufenprofil (qkv/attn/wo/ffn/head) auf der NodeMCU selbst. Bislang gibt es nur
  QEMU-Werte vom alten ESP32 und T2/T3.]
- Berührung mit den Schwester-Vorgängen: Ternäre Gewichte für minGRU stehen im geplanten Spec 011, werden
  aber in `subbit-gewichte` bewertet. Der Kompressions-Hybrid (PPM/N-Gramm plus RNN plus Mischer) und
  Spec 013 gehören zu `flash-ngramm-mischer`; ein rekurrenter Kern wäre dort der „kleine RNN-Teil“. Die
  unbelegten Kandidaten (Tsetlin, Logikgatter, HDC …) gehören zu `unbelegte-architekturen`. Diese
  Bewertung betrifft nur die Wahl des dichten Kerns (Transformer gegen minGRU/sLSTM/RWKV-4).

## Sources

- research/2026-11-architektur/04-architekturen.md §1–3, §7, Vorbehalte (repo, policy: local file)
- research/2026-11-architektur/01-performance-boost.md §1–2, §5 (repo, policy: local file)
- In der Recherche zitierte Primärquellen, in diesem Schritt nicht neu abgerufen:
  https://arxiv.org/abs/2410.01201, https://arxiv.org/pdf/2305.13048, https://arxiv.org/pdf/2503.14456v2,
  https://arxiv.org/pdf/2405.04517, https://arxiv.org/abs/2509.05488v1, https://arxiv.org/pdf/2609.29397
  (host: arxiv.org, policy: not fetched, cited via verified research)
- specs/ROADMAP.md; .specify/memory/constitution.md; bench/results/baseline.md
- specs/005-nodemcu-port/measurements.md; specs/007-benchmark-kpi-bericht/measurements.md;
  specs/009-fragen-verstehen/measurements.md; specs/002-observability/measurements.md
- runtime/src/model.c, runtime/src/console.c, runtime/include/utiny_console.h,
  training/configs/chemie-009.toml (repo, policy: local file)
