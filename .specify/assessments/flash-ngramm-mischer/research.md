# Idea Research: Flash-N-Gramm-Gedächtnis mit Mischer

- **Slug**: flash-ngramm-mischer
- **Created**: 2026-12-08
- **Evidence confidence (overall)**: medium (die Mechanik ist extern gut belegt, aber nur auf
  GPU/PC; für unser Regime gibt es keine Messung, und der heutige Produktstand verkleinert den Nutzen)

Bezug: Aufnahme [`intake.md`](intake.md). Schwester-Vorgänge derselben Neubewertung:
`rekurrenter-kern` (Kern, an den der Mischer andocken würde), `subbit-gewichte` (konkurriert um
dasselbe Flash), `unbelegte-architekturen` (u. a. Product-Key-Speicher, kNN-LM). Diese Recherche
bewertet nur das N-Gramm-/PPM-Gedächtnis im Flash und den Mischer.

## Users & Demand

- Der einzige Nutzer ist der Projektinhaber; die Idee stammt aus der eigenen Recherche, nicht aus
  einem beobachteten Fehler auf dem Board. — [source: `intake.md`, `research/2026-11-architektur/README.md`
  Kernaussage 6] (confidence: high)
- Das Produktziel der Roadmap ist „korrekte Fakten vor freier Sprache“. Fakten kommen seit Spec 008
  aus dem Wissens-Image (UTKI), seit Spec 009 findet ein Lexikon die Begriffe und das Netz wählt nur
  die Ansicht. — [source: `specs/ROADMAP.md` Entscheidungen und Schritte 3–4] (confidence: high)
- Freien Text schreibt das Netz nur noch für Begrüßung, Abweisung und kurze Begriffserklärungen
  (Spec 006); Spec 010 will auch Definitionen aus dem Wörterbuch bauen und das Sprachmodell „nur noch
  für Begrüßung, Smalltalk und Abweisung“ nutzen. Damit schrumpft genau der Teil, den ein
  N-Gramm-Mischer verbessern würde. — [source: `specs/006-hybrid-chemielehrer/spec.md` Input,
  `specs/ROADMAP.md` Schritt 5] (confidence: high)
- Kein offener Bug, keine Messung und kein Demo-Fehler zeigt heute, dass schlechte Sprachqualität
  der Engpass ist. S3 (Grammatik ok) liegt in der Baseline bei 100 %. —
  [source: `bench/results/baseline.md`] (confidence: high)

## Prior Art

- **Hybride aus Zähl- und Netzmodell** (Recherche 4 §4, Sicherheit high, 3-0): ∞-gram interpoliert
  mit neuronalen LMs senkt die Perplexity um bis zu 73 % (Bestfall); ein Gate mit ≤ 2.572 Parametern
  aus 11 billigen Count-Features mischt 5-gram-KN und LSTM besser als ein statisches Ensemble
  (28,70 statt 29,80 auf 1B Word). Wortbasiert, GPU, Gewinn hängt an In-Domain-Referenzdaten von
  360B–1,4T Tokens. — [source: `research/2026-11-architektur/04-architekturen.md` §4;
  arxiv.org/abs/2401.17377, arxiv.org/pdf/1804.07705v2.pdf] (confidence: high für die Mechanik,
  low für die Übertragung)
- **Kompression als Vorhersage** (Recherche 4 §5, medium): Context-Mixing ist auf kleinen Daten
  gleichauf oder besser als ein neuronales Modell; cmix/PAQ sind selbst Hybride mit Mischer. Die
  Kleindaten-These beruht auf zwei Datenpunkten (2-1), Nacrith ist ein Einzelautor-Preprint. —
  [source: ebd. §5; bellard.org/nncp] (confidence: medium)
- **Engram, gehashte N-Gramm-Embeddings in langsamem Speicher** (Recherche 4 §6, medium): < 3 %
  Durchsatzverlust, aber nur, weil PCIe-Transfer und GPU-Rechnung überlappen; Gewinn klein
  (ΔLoss ≈ 0,014) bei 4B–10B Parametern; eine Primärquelle ohne Replikation. Die Übertragung auf
  „64K Zeilen × 32 B ≈ 2 MB, 8 Zeilen pro Zeichen“ ist eine ungeprüfte eigene Ableitung der Recherche.
  — [source: ebd. §6; arxiv.org/html/2601.07372v1] (confidence: medium / low für die Übertragung)
- **Widerlegt** in derselben Recherche: ∞-gram trifft 47 % der Tokens (0-3); der große Gewinn
  von Nacriths N-Gramm-Skip (0-3). Die Plattform HITgram ist als Beleg unbrauchbar (§8). —
  [source: ebd. „Widerlegte Aussagen“, §8] (confidence: high)
- **Lücke:** Keine geprüfte Quelle untersucht Kern + Hash-N-Gramm im Flash + winziges Gate auf
  einem Mikrocontroller. Das ist eine Forschungslücke, kein Beleg für Nutzen. — [source: ebd.
  Vorbehalt 6] (confidence: high)
- **Intern:** Ein Datenblock außerhalb des gemappten Megabytes, per `ESP.flashRead` gelesen,
  existiert schon (Wissens-Image ab 0x100000, Klassifikator ab 0x110000). Der Zugriffsweg ist also
  erprobt; ein N-Gramm-Image wäre das dritte Image dieser Art. — [source:
  `firmware-nodemcu/ld/eagle.flash.4m.ultratiny.ld` Kopfkommentar, `Makefile` `nodemcu-flash-facts`,
  `nodemcu-flash-qc`] (confidence: high)
- **Intern, verworfene Nachbaridee:** `polynom-residual-wissen` wurde mit `kill` beendet, u. a. weil
  Flash nicht der Engpass ist. — [source: `.specify/assessments/polynom-residual-wissen/decision.md`]
  (confidence: high)

## Market & Context

- Ohne diese Idee bleibt der Weg der Roadmap: Kern-Labor (011), neuer Kern (012), dann 013. Die
  Roadmap hat den Kompressions-Hybrid schon als **Vorversuch in Spec 011** und als eigenen
  **Schritt 8 (Spec 013)** eingeplant. Die Kosten des Nichtstuns sind heute null; der Vorversuch
  ist bereits vorgesehen. — [source: `specs/ROADMAP.md` Schritte 6 und 8] (confidence: high)
- Die Alternative für bessere Kurzerklärungen ist, sie wie Fakten aus dem Image zu holen
  (Spec 010, „Definitionen aus dem Wörterbuch“) statt sie vom Netz schreiben zu lassen. —
  [source: `specs/ROADMAP.md` Schritt 5] (confidence: high)

## Data & Constraints

- **Flash-Fenster:** Nur 0x000000–0x0FFFFF ist gemappt; Firmware (352 KB) und Modell (672 KB
  Bereich, 601 KB belegt) füllen es ganz. Eine Tabelle von 0,5–3 MB muss außerhalb liegen und
  per `flashRead` in RAM-Puffer gelesen werden. — [source: `firmware-nodemcu/include/layout.h`,
  `ld/eagle.flash.4m.ultratiny.ld`, `bench/results/baseline.md` R2] (confidence: high)
- **Freies Flash:** 0x120000 bis zum (ungenutzten) Dateisystem bei 0x500000 sind rund 3,9 MB frei;
  das Dateisystem-Gebiet 0x500000–0x5FA000 ist laut Linker-Skript ungenutzt. Platz ist also da;
  eine 2-MB-Tabelle passt. — [source: `ld/eagle.flash.4m.ultratiny.ld`; Adressrechnung eigene]
  (confidence: high)
- **Constitution II** verlangt, dass *Gewichte* gemappt aus dem Flash gelesen werden und mit der
  Firmware ins 1-MB-Fenster passen. Ob eine N-Gramm-Zähltabelle „Gewichte“ ist, ist eine
  Auslegungsfrage. Das UTKI-Image liegt schon außerhalb, ohne Amendment, weil es Fakten sind.
  Engram-artige gelernte Embeddings im Flash wären eher Gewichte. — [source:
  `.specify/memory/constitution.md` II, Technical Constraints] (confidence: medium)
- **Neues Format:** Eine N-Gramm-Tabelle braucht ein eigenes Image-Format mit Magic und Version
  (Constitution IV) und Paritätstests C/Python (III). — [source: Constitution III, IV] (confidence: high)
- **Kosten der Flash-Zugriffe (eigene Überschlagsrechnung, ungemessen):** Das heutige Modell liest
  pro Zeichen alle ~601 KB Gewichte durch den Flash-Cache (bei 4,8 Zeichen/s ≈ 200 ms pro Zeichen).
  8 zusätzliche Zeilen à 32 B sind 256 B, also unter 0,05 % der heute schon pro Zeichen gelesenen
  Bytes. Selbst wenn jeder `flashRead`-Aufruf einige zehn µs Verwaltungsaufwand kostet, läge das
  weit unter 1 % von 200 ms. Die Frage aus der Aufnahme („kosten die Zugriffe mehr als sie
  sparen?“) ist für den heutigen Kern damit vermutlich unkritisch; kritisch wird sie erst, wenn
  ein kleiner rekurrenter Kern (`rekurrenter-kern`) pro Zeichen nur noch wenige KB liest. —
  [ASSUMPTION; `flashRead`-Zeit auf dem Board nie gemessen, Roadmap Schritt 6 plant den
  Mikrobenchmark] (confidence: low)
- **Korpus:** Es gibt keinen großen deutschen Fließtext zum Thema. Die Trainingsdaten (~1,1 MB
  unter `training/data/`) sind überwiegend aus Fakten × Vorlagen erzeugte Frage-Antwort-Paare plus
  551 geprüfte Kurzerklärungen; der S1-Prüftext (21 KB) ist nur zur Auswertung da. Ein N-Gramm
  über diesen Daten lernt vor allem die Vorlagen nach, die das Wissens-Image ohnehin abbildet. —
  [source: `training/README.md` Pipeline Schritt 1, `training/data/`, `bench/suites/chemie/text/s1.txt`
  Kopf, `wc -l training/data/facts/chemie_kurz.tsv`] (confidence: high für die Größen, medium für
  die Folgerung)
- **Die Ziel-Kennzahl S1 ist für das heutige Modell nicht aussagekräftig:** Das Q&A-Modell kommt
  auf 13,3 Bit pro Zeichen, schlechter als gleichverteilt (6,4), weil es nie Fließtext gesehen hat.
  Spec 007 hält fest, dass S1/S2 erst für die Sprachkerne von 011–013 aussagekräftig werden. Ein
  N-Gramm-Mischer würde S1 auf dem heutigen Modell fast sicher drastisch verbessern, ohne dass das
  etwas über das Produkt sagt. — [source: `bench/results/baseline.md` S1,
  `specs/007-benchmark-kpi-bericht/measurements.md` „Observation: S1 and S2“] (confidence: high)
- **RAM:** Ein Mischer mit < 1.000 Parametern und ein paar Zeilenpuffer (256 B) kosten wenig;
  die Arena liegt heute bei 35.504 von 35.840 B erlaubten. Jede zusätzliche Puffer-Byte ist
  beim heutigen Transformer knapp; mit einem rekurrenten Kern ohne KV-Cache wäre Luft. —
  [source: `bench/results/baseline.md` Budget] (confidence: high)

## Evidence Against the Idea

- **Der Nutzen landet dort, wo das Produkt das Netz gerade abbaut.** Fakten, Begriffe und bald
  Definitionen kommen aus Strukturen im Flash; das Netz schreibt nur noch kurze Standardtexte.
  Ein besseres Zeichenmodell verbessert F1–F9 nicht direkt. — [source: ROADMAP Schritte 3–5]
- **Kein passender In-Domain-Korpus.** Die externen Gewinne hängen an großen In-Domain-
  Referenzdaten; wir haben ~1 MB synthetischen Vorlagentext. — [source: 04 §4 Vorbehalt; `training/data/`]
- **Die beste Zielgröße (S1) ist heute bedeutungslos** und würde einen Scheinerfolg zeigen. —
  [source: 007 measurements]
- **Abhängigkeit vom Kern:** Der Vergleich „Netz allein gegen Netz + N-Gramm“ ist erst mit einem
  echten Sprachkern (011/012) sinnvoll; davor misst man den Q&A-Transformer, der ohnehin ersetzt
  werden soll. — [source: ROADMAP Schritte 6–8]
- **Format- und Constitution-Aufwand:** neues Image-Format, Parität, evtl. Amendment zu II;
  Constitution V verlangt Messungen vor zusätzlicher Komplexität. — [source: Constitution II, V]
- **Externe Belege sind Größenordnungen entfernt** (5M–10B Parameter, GPU, wortbasiert), mehrere
  Preprints ohne Replikation. — [source: 04 Vorbehalte 1, 4]

## Gaps & Open Questions

- [NEEDS CLARIFICATION: Welche Produkt-Kennzahl soll das Flash-Gedächtnis verbessern, wenn Fakten
  aus dem Image kommen? Kandidaten: S3 und F5 bei Kurzerklärungen, F1/F8 als zusätzliche Merkmale
  für die Ansichtswahl, oder nur S1 eines künftigen Sprachkerns.]
- [NEEDS CLARIFICATION: Gibt es eine Quelle für deutschen Fließtext zum Thema mit klarer Lizenz
  (Constitution IV), oder bleibt der Korpus synthetisch?]
- [NEEDS CLARIFICATION: Gilt eine Zähltabelle als „Gewichte“ im Sinne von Constitution II?]
- Gemessen werden muss: `flashRead`-Zeit für 8 × 32 B zufällig auf der NodeMCU (Spec-011-Mikrobenchmark).
- Offen bis `rekurrenter-kern` entschieden ist: welcher Kern der Partner des Mischers ist.

## Sources

- `research/2026-11-architektur/04-architekturen.md` §4–6, §8, Vorbehalte, Offene Fragen (repo)
- `research/2026-11-architektur/README.md` (repo)
- `specs/ROADMAP.md`, `.specify/memory/constitution.md` (repo)
- `bench/results/baseline.md`, `specs/007-benchmark-kpi-bericht/measurements.md` (repo)
- `firmware-nodemcu/include/layout.h`, `firmware-nodemcu/ld/eagle.flash.4m.ultratiny.ld`, `Makefile` (repo)
- `training/README.md`, `training/data/` (repo)
- Externe Quellen nur über die geprüfte Recherche zitiert, in dieser Stufe nicht neu abgerufen:
  arxiv.org/abs/2401.17377, arxiv.org/pdf/1804.07705v2.pdf, arxiv.org/html/2601.07372v1,
  arxiv.org/html/2602.19626v2, bellard.org/nncp (host: arxiv.org, bellard.org; policy: not fetched)
