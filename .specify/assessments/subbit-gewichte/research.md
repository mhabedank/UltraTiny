# Idea Research: Ternäre und 2-Bit-Gewichte

- **Slug**: subbit-gewichte
- **Created**: 2026-12-08
- **Evidence confidence (overall)**: medium (Repo-Fakten hoch; alles zum Tempo auf dem ESP8266 niedrig,
  weil nirgends gemessen)

Messbasis: Stand `main` vom 2026-12-08 (Commit `c24d37d`), Dateien unter `models/`,
`firmware-nodemcu/include/layout.h`, `runtime/src/mathx.c`, Messprotokolle der Specs 005, 007, 009.

## Users & Demand

- Nutzer sind alle, die ein Modell auf die NodeMCU flashen und mit dem Board sprechen; Entscheider ist
  der Projektinhaber. Ein Wunsch nach einem größeren Netz ist nirgends dokumentiert; die Idee kommt
  aus der eigenen Architektur-Recherche, nicht aus einem gemessenen Mangel. — [source: intake.md,
  `specs/ROADMAP.md` Offene Punkte] (confidence: high)
- Die Roadmap verlagert Wissen aus den Gewichten in Struktur: Wissens-Image (Spec 008), Lexikon und
  Klassifikator (Spec 009), Vorlagen-Antworten (Spec 010, „Sprachmodell nur noch für Begrüßung,
  Smalltalk und Abweisung“). Der Bedarf an Netz-Parametern sinkt damit eher. — [source:
  `specs/ROADMAP.md` Schritte 3–5, Recherche README Kernaussage 1–2] (confidence: high)

## Prior Art

- **Intern:** Gewichte sind int8 mit Skala pro Zeile, direkt aus dem gemappten Flash gelesen, in
  32-Bit-Wörtern (`ut_dot_i8`: 1 Laden, 4 Bytes auspacken, 4 Multiplikationen pro Wort). Aktivierungen
  werden vor jeder Matrix auf int8 quantisiert; Skalierung, Normierung und Softmax laufen in
  Software-Gleitkomma. — [source: `runtime/src/mathx.c`, `runtime/src/forward.c`] (confidence: high)
- **Intern:** Quantisierungsbewusstes Training für int8 mit Straight-Through-Schätzer gibt es schon
  (`model.qat = True`); ternäres Training wäre eine Erweiterung davon. — [source:
  `training/src/ultratiny/model.py` Z. 6–8, 61–81] (confidence: high)
- **Intern:** Roadmap Schritt 6 (Spec 011, noch nicht angelegt) plant genau diesen Versuch:
  minGRU 200K/600K int8 gegen ternär bei gleichem Flash, QAT von Anfang an, auf dem Board
  Addieren/Subtrahieren gegen int8-Multiplikation inklusive Entpacken. — [source: `specs/ROADMAP.md`
  Schritt 6] (confidence: high)
- **Extern:** bitnet.cpp TL2 1,67 Bit/Gewicht, I2_S 2 Bit; T-MAC rechnet per Tabellen-Lookup, Kosten
  linear in der Bitbreite; FTerViT ternär 4 pro Byte, mit Distillation geringer Verlust. Alle großen
  Beschleunigungen (bis 6,6×) auf SIMD-CPUs. — [source: Recherche 01 §3–4] (confidence: medium)
- **Extern, einzige MCU-Messung:** ternäre Matmul auf dem ESP32-S3 1,71× schneller als FP32 (nicht
  als int8), Kernel-Ebene, unoptimiertes Entpacken. — [source: Recherche 01 §4] (confidence: medium)
- **Extern:** 8,3M-Parameter-Modell auf 160-MHz-Cortex-M7 aus 3,62 MB Flash (Q4_0) mit etwa 1 Token/s
  – mehr Parameter heißt auf einem Kern proportional langsamer. — [source: Recherche 01 §3,
  Vorbehalte] (confidence: medium)

## Market & Context

- Kosten des Nichtstuns: Das Netz kann bei int8 nicht mehr wachsen (siehe unten), aber kein
  Roadmap-Schritt verlangt ein größeres Netz. — [source: Daten unten, `specs/ROADMAP.md`]
  (confidence: high)
- Alternativen zu mehr Parametern, die die Roadmap schon verfolgt: Faktentabelle/Wissens-Image
  (Recherche 01 §6: Flash-Tabellen fassen etwa 20× mehr Wissen als das Netz), anderer Kern
  (Spec 011/012, Vorgang `rekurrenter-kern`), Flash-N-Gramm-Gedächtnis (Spec 013, Vorgang
  `flash-ngramm-mischer`). — [source: Recherche README, `specs/ROADMAP.md`] (confidence: high)

## Data & Constraints

- **Der Engpass ist das gemappte Fenster, nicht die 4 MB.** Der ESP8266 mappt nur das erste MB;
  Firmware 352 KB, Modellbereich 672 KB (688.128 B). Constitution I/II: Gewichte ≤ 700 KB, im
  gemappten Fenster, an Ort und Stelle gelesen, ≥ 10 % Reserve. — [source:
  `firmware-nodemcu/include/layout.h`, `specs/005-nodemcu-port/contracts/flash-layout.md`,
  `.specify/memory/constitution.md`] (confidence: high)
- **Modellbereich zu 87 % belegt:** `nodemcu.utny` 601.404 B, `schach-009.utny` 602.328 B von
  688.128 B; mit 10 % Reserve bleiben ca. 18 KB, also etwa 3 % mehr Parameter bei int8. — [source:
  `models/`, eigene Rechnung] (confidence: high)
- **Richtigstellung zur Aufnahme:** Die 57 % aus `polynom-residual-wissen` betreffen das
  Wissens-Image (UTKI, 33.392 von 58.982 B, außerhalb des gemappten Fensters per `flashRead`), nicht
  das Netz. — [source: `.specify/assessments/polynom-residual-wissen/research.md`, `layout.h`]
  (confidence: high)
- **Tempo ist schon am Limit:** Budget ≥ 5 Zeichen/s (Constitution); gemessen 5,1 (Spec 005), in der
  Baseline T2 4,8 und T3 3,8 Zeichen/s, T1 178 ms. — [source: `specs/005-nodemcu-port/measurements.md`,
  `bench/results/baseline.md`] (confidence: high)
- **Wohin die Zeit geht, ist unbekannt:** Spec 005 schätzte vorab ca. 30 ms int8-MAC, 30–60 ms
  Flash-Streaming, 25–30 ms Software-Gleitkomma (Summe 90–120 ms); gemessen sind ca. 200 ms pro
  Zeichen. Die Aufteilung wurde nie gemessen. — [source: `specs/005-nodemcu-port/research.md`
  Z. 104–112, keine Treffer in den Messprotokollen] (confidence: high)
- **Folge für „4× Parameter“:** Bei 2 Bit passen ca. 2,4M Parameter in den heutigen Bereich, aber
  jedes Zeichen rechnet dann etwa 4× so viele Gewichte. Ohne einen Kernel, der pro Gewicht ≥ 4×
  schneller ist als int8, fällt T2 deutlich unter 5 Zeichen/s. — [ASSUMPTION: Hochrechnung aus
  Zeit ∝ Gewichte pro Zeichen; Recherche 01 Vorbehalte stützt die Richtung] (confidence: medium)
- **Folge für „gleiche Parameter, weniger Bytes“:** 4× weniger Flash-Wörter pro Zeichen. Gewinn nur,
  wenn das Flash-Streaming einen großen Teil der 200 ms ausmacht und das Entpacken weniger kostet als
  gespart wird. Beides ungemessen. — [source: Recherche 01 §4–5 (Bandbreiten-These nur „low“,
  Verallgemeinerung widerlegt)] (confidence: low)
- **Kernel-Skizze aus der Recherche:** Tabellen mit Teilsummen der Aktivierungen pro Eingabevektor
  (4 oder 16 Einträge je Gruppe), indiziert mit gepackten 2-Bit-Gruppen aus 32-Bit-Wörtern. Bei
  16 Einträgen × int32 je Paar von Eingaben braucht eine 128er-Zeile ca. 4 KB Arena, eine 512er-Zeile
  ca. 16 KB – bei 36 KB Arena-Grenze ein echter Kostenpunkt. — [source: Recherche 01 §4; RAM-Zahl
  ASSUMPTION, eigene Rechnung] (confidence: medium)
- **Regeln:** Constitution II erlaubt ≤ 8 Bit pro Gewicht, Sub-Bit braucht also keine Änderung der
  Constitution; das Modellformat UTNY bekommt aber eine neue Version, Exporter, Loader und
  Paritätsvektoren ändern sich mit (III, Workflow-Regeln). — [source: `.specify/memory/constitution.md`]
  (confidence: high)

## Evidence Against the Idea

- Mehr Parameter kosten Tempo, und das Tempo-Budget ist schon gerissen (T2 4,8 < 5). „4× so viele
  Parameter“ und „schneller“ schließen sich ohne gemessenen ≥ 4×-Kernel aus. — [source: Data &
  Constraints] (confidence: medium)
- Die Roadmap braucht kein größeres Netz: Wissen liegt im Image, Frageart erkennt ein 13,7-KB-
  Klassifikator, Antworten kommen aus Vorlagen. — [source: `specs/ROADMAP.md` Schritte 3–5,
  `specs/009-fragen-verstehen/measurements.md`] (confidence: high)
- Wissenskapazität pro Parameter sinkt bei niedriger Bitbreite (int4: 0,7 statt 2 Bit/Parameter);
  für ternär ungeprüft. — [source: Recherche 01 §6] (confidence: medium)
- Qualitätsverlust bei 60K Parametern +5 % (Transformer) bis +28 % (gated SSM), Einzelquelle, nicht
  begutachtet, konfundiert. Wahrscheinlicher Nachfolgekern (minGRU) ist rekurrent, also eher auf der
  schlechten Seite. — [source: Recherche 01 §3, Vorbehalte] (confidence: low)
- Es gibt keine einzige Messung auf einem Chip ohne SIMD gegen int8. Die einzige MCU-Zahl (1,71×)
  ist gegen FP32. — [source: Recherche 01 §4, README] (confidence: high)
- Der Board-Mikrobenchmark, der die Kernfrage beantwortet, steht bereits in Roadmap Schritt 6.
  — [source: `specs/ROADMAP.md`] (confidence: high)

## Gaps & Open Questions

- [NEEDS CLARIFICATION: Aufteilung der ca. 200 ms pro Zeichen auf Flash-Wartezeit, int8-MAC und
  Software-Gleitkomma auf dem Board. Ohne diese Zahl ist jeder Tempo-Gewinn durch weniger Bytes
  Spekulation.]
- [NEEDS CLARIFICATION: Matvec-Zeit pro Gewicht auf dem Board: int8 gegen 2-Bit/ternär
  (Verzweigung, Maske, Tabellen-Lookup), inklusive Entpacken und Tabellen-Aufbau.]
- [NEEDS CLARIFICATION: Qualitätsverlust ternär bei 200K/600K im gewählten Kern (hängt an
  `rekurrenter-kern`).]
- [NEEDS CLARIFICATION: Ließe sich mehr Flash nutzen, ohne Sub-Bit (z. B. andere MB-Segmente mappen
  oder Gewichte per `flashRead` streamen)? Würde Constitution II berühren; nicht recherchiert.]

## Sources

- Repository-Dateien (lokal gelesen, kein Abruf): `research/2026-11-architektur/01-performance-boost.md`,
  `research/2026-11-architektur/README.md`, `specs/ROADMAP.md`, `.specify/memory/constitution.md`,
  `.specify/assessments/polynom-residual-wissen/`, `firmware-nodemcu/include/layout.h`,
  `specs/005-nodemcu-port/{research,measurements}.md`, `specs/005-nodemcu-port/contracts/flash-layout.md`,
  `specs/009-fragen-verstehen/measurements.md`, `bench/results/baseline.md`, `runtime/src/{mathx,forward}.c`,
  `training/src/ultratiny/model.py`, `models/`
- Externe Quellen nur aus zweiter Hand über Recherche 01 (arXiv 2502.11880, 2407.00088, 2605.21171,
  2609.29397, 2404.05405); in diesem Lauf keine Web-Abrufe.
