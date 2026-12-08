# Concept: Rekurrenter Kern statt Transformer

- **Slug**: rekurrenter-kern
- **Created**: 2026-12-08
- **Recommended option**: B: Kern-Labor, nur dichter Kern, gemessen an der echten Aufgabe

## Options

### Option A: Transformer behalten, nur verschlanken

- **Sketch**: Kein neuer Kern. Der Transformer bekommt einen kürzeren Kontext oder wird schmaler,
  passend zur heutigen Nutzung: ein Durchlauf pro Frage, kurze Netz-Ausgabe. Pro Kontext-Position kostet
  der KV-Speicher heute 288 B (4 Schichten × K/V × 32 int8 plus Skalen). Bei 64 statt 104 Positionen
  wären das etwa 11,5 KB weniger Arena. Das Schachmodell 2×64 kommt mit 11,5 KB Arena aus und erreicht
  mit Variante B dieselbe Qualität (F1 70,7 %) wie 4×128.
- **Appetite**: small (Tage). Konfiguration, Training, Benchmark; kein neues Format.
- **Trade-offs**: Gewinnt sofort RAM und bei kleinerem Modell auch Tempo, ohne Paritäts- und Formatarbeit.
  Opfert jede Aussicht auf längeren Kontext (die Fragen werden eher kürzer). T3 bleibt unter T2. Die
  Frage, ob ein rekurrenter Kern besser wäre, bleibt offen.
- **Rabbit holes**: Mit kürzerem Kontext wird die Fragelänge kleiner als 70 Zeichen, und Smalltalk-
  Antworten müssen hineinpassen. Datengenerator und Konsole schneiden dann mehr ab.

### Option B: Kern-Labor, nur dichter Kern (verkleinerter Schritt 6 / Spec 011)

- **Sketch**: Ein Labor-Schritt vergleicht auf dem PC den heutigen Transformer, einen verschlankten
  Transformer (Option A als Referenz) und rekurrente Kerne mit Vektorzustand (minGRU/minLSTM, sLSTM,
  RWKV-4-artig) bei etwa 60K, 200K und 600K Parametern. Gemessen werden int8 mit simulierter
  Ganzzahl-Arithmetik, 3 Seeds, die echte Aufgabe (Variante A: F1/F3/F4 auf Chemie und Schach, dazu
  Smalltalk und Abweisung) und die Arena. S1/S2 kommen nur dazu, wenn ein Modell auch Fließtext sieht.
  Auf dem Board misst eine kleine Mikrobenchmark-Firmware das Stufenprofil des heutigen Transformers und
  einen rekurrenten Schritt mit Sigmoid-Tabelle (µs pro Zeichen). Ergebnis ist ein Laborbericht mit der
  Empfehlung, ob und mit welchem Kern Schritt 7 (Spec 012) startet. Ternär und Flash-N-Gramm gehören
  nicht dazu (Schwester-Vorgänge).
- **Appetite**: medium (wenige Wochen). PC-Trainings klein auf der CPU, Chemie auf dem Spark, eine
  Mikrobenchmark-Firmware ohne neues Modellformat.
- **Trade-offs**: Gewinnt eine belastbare Entscheidung im eigenen Regime und verankert die
  Mess-Pflichten aus Principle II/V vor dem teuren Umbau. Kostet Zeit ohne sichtbare Board-Verbesserung.
  Risiko: Die Labor-Kerne in Python (Ganzzahl-Simulation) weichen von einem späteren C-Kernel ab.
  Deshalb muss die Referenz-Rechnung im Labor schon bitgenau gedacht sein.
- **Rabbit holes**: Die Kandidatenliste wächst (RWKV-7 mit kleinen Heads, Griffin, Hawk …).
  Sigmoid/Tanh als Ganzzahl-Tabelle und die Skalierung des Zustands machen Arbeit. Fließtext-Training
  für S1/S2 wäre ein eigener Datenstrang. Ohne die Spark-Läufe aus Spec 009 fehlt die Chemie-Baseline.

### Option C: Direkt minGRU auf das Board (Schritt 7 ohne Labor)

- **Sketch**: Die Hypothese der Roadmap gleich umsetzen: UTNY v4 mit Architektur-Feld, minGRU-Kernel in
  C, Python-Referenz, Parität, Training auf dem Spark, Board-Messung gegen den Transformer.
- **Appetite**: large (Monate, inklusive Format- und Paritätsarbeit).
- **Trade-offs**: Gewinnt schnell ein lauffähiges Ergebnis, wenn die Hypothese stimmt. Riskiert den
  ganzen Umbau auf eine einzelne Zahl aus einem 5M-Modell ohne Seeds. Verstößt gegen den Geist von
  Principle V (Komplexität erst nach Messung). Sitzt der Kern am Ende schlechter, ist der Aufwand verloren.
- **Rabbit holes**: Formatwechsel mit zwei Kernen im Loader, Parität des neuen Kernels, Training-Tuning
  bei sehr kleinen RNNs, Rückwirkung auf die Varianten A/B aus Spec 009.

## Recommendation

**Option B.** Das Problem ist eine fehlende Entscheidungsgrundlage, kein akuter Schmerz auf dem Board
(problem.md). B liefert diese Grundlage mit mittlerem Aufwand. Es misst an der Aufgabe, die das Netz
wirklich hat, statt an S1/S2, die beim heutigen Modell nichts aussagen. Und es nimmt die billige
Alternative A als Referenz mit. Gewinnt der verschlankte Transformer oder ist der Kern nach 009 nur noch
für Smalltalk da, endet die Sache ohne teuren Formatwechsel. Gewinnt ein rekurrenter Kern über der
Rauschschwelle und gibt er ca. 25 KB Arena frei, startet Spec 012 mit Messwerten statt Hypothese.
Damit sind Labor (011) und Einbau (012) getrennt entschieden (Frage 5 der Aufnahme).

Gegenüber Roadmap-Schritt 6 ist B schmaler: Ternäre Gewichte (→ `subbit-gewichte`) und der
Kompressions-Hybrid (→ `flash-ngramm-mischer`) fallen heraus und werden dort bewertet. Ob sie
später im selben Labor laufen, entscheidet die Gruppe „Features“ mit den anderen Urteilen.

## Out of Scope (for the recommended option)

- Neues Modellformat, C-Kernel im Produktpfad, Board-Firmware mit neuem Kern (das ist Spec 012).
- Ternäre/Sub-Bit-Gewichte, Flash-N-Gramm-Gedächtnis, PPM-Hybrid, Mischer.
- Kerne mit Matrixzustand in voller Größe (RWKV-7 Head 64, mLSTM).
- Unbelegte Architekturen (Tsetlin, Logikgatter, HDC …).
- Änderungen am Wissenspfad (UTKI, Lexikon, Variante B des Klassifikators).
- Budget-Erhöhungen.

## Assumptions to Validate

- Die Aufgabe des Netzes bleibt nach 009/010 mindestens Smalltalk und Abweisung. Mit Variante A ist auch
  die Frageart dabei. Ein Sprachkern wird also weiter gebraucht.
- Frei werdende Arena hat einen Wert (Reserve für Spec 010 und ein späteres Flash-Gedächtnis), auch wenn
  noch kein Feature sie fest beansprucht.
- Kleine rekurrente Kerne lassen sich bei 60K–600K Parametern auf CPU und Spark in vertretbarer Zeit
  trainieren (Parallel-Scan).
- Sigmoid/Tanh als Ganzzahl-Tabelle reichen für int8-Qualität. Der Zustand lässt sich ohne FPU stabil
  halten.
- Ein Stufenprofil auf der NodeMCU ist mit der vorhandenen `ut_prof`-Instrumentierung messbar.
- Mehrrunden-Gespräche sind kein kurzfristiges Ziel. Ist das falsch, wird S2 Pflicht-Kennzahl im Labor.
