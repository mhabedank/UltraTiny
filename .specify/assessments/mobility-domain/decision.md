# Decision: UltraTiny in der Mobilität zeigen

- **Slug**: mobility-domain
- **Decided**: 2026-12-08
- **Verdict**: go (Option 3, Fahrprofil-Generator; Wahl des Inhabers vom 2026-12-08)
- **Artifacts reviewed**: intake.md | research.md | problem.md | concept.md

## Verlauf

Eine erste Fassung dieser Datei (gleicher Tag) lautete **go** für Option 7 (Regelwissen-Auskunft als
drittes Faktenthema) und wurde an „Features“ übergeben (Spec 014 reserviert, inzwischen angehalten).
Der Inhaber fand das zu eng: Er will generative KI allgemein denken, nicht nur ein Frage-Antwort-
Sprachmodell, und mehrere Vorschläge zur Auswahl. Rechtliche Fragen sind kein Kriterium (PoC). Eine
zweite Recherche-Runde hat sieben Vorschläge geliefert (`concept.md`).

## Scorecard

| Criterion | Rating | Justification |
|-----------|--------|---------------|
| Problem validity | adequate | Anliegen des Inhabers (Fachgebiet, Publikum); breiter gefasst als in der ersten Fassung. |
| Evidence strength | adequate | Prinzip (Vorhersage = Kompression = Überraschung) gut belegt; MCU-Lücke „nicht gefunden“; mehrere Zahlen aus Such-Auszügen (arxiv gesperrt). |
| Value vs. inaction | adequate | Messbarer Mobility-PoC statt fremdem Fach; Nichtstun kostet technisch nichts. |
| Feasibility / appetite | adequate | Optionen 3, 4, 7 small; 1, 2, 6 medium; 5 medium bis large (Daten fehlen). |
| Strategic fit | strong | Optionen 1 und 2 decken sich mit Roadmap 011–013 (rekurrente Kerne, n-Gramm plus Mischer = Context Mixing) und Constitution III (bitgenaue Parität). |
| Risk posture | adequate | Hauptrisiken bekannt: Bitgenauigkeit (1), CAN-Echtzeit (2), Spielerei-Eindruck (3), Datenmangel (5). |

## Wahl des Inhabers (2026-12-08)

Auf die Rückfragen hat der Inhaber gewählt: **Option 3, Fahrprofil-Generator** als schneller Einstieg;
**ESP8266 bleibt Pflicht**; **nur offene Datensätze** (keine eigenen Messfahrten). Damit ist die
Klärung erledigt, das Urteil ist **go**. Die Begründung „needs-clarification“ unten bleibt als
Verlauf stehen.

## Verdict & Rationale (vor der Wahl)

**needs-clarification.** Die Vorschläge sind geformt und tragfähig, aber der Inhaber hat ausdrücklich
die Auswahl für sich verlangt. Ohne seine Wahl würde eine Übergabe wieder an ihm vorbei entscheiden.
Sobald er gewählt hat, wird diese Datei auf **go** gesetzt und die Übergabe an „Features“ (Spec 014)
neu geschrieben.

## If needs-clarification

- **Blocking questions**:
  - [NEEDS CLARIFICATION: Welcher Vorschlag oder welche Kombination (1 Funk-Kompressor, 2 Überraschungs-
    Alarm, 3 Fahrprofil-Generator, 4 nächster Halt, 5 Ladesäule erklärt sich, 6 Freitext → LoRa-Befehl,
    7 Regelwissen)?]
  - [NEEDS CLARIFICATION: ESP8266 Pflicht, oder darf der PoC einen ESP32-S3 nutzen?]
  - [NEEDS CLARIFICATION: Eigene Messdaten möglich (Fahrten, E-Bike-Akku, Wallbox-Logs)?]
- **Nicht blockierend** (klärt die Spec): Ersetzt Mobility Chemie als Demo-Thema? Zielgruppe und
  Erfolgsmaß der LinkedIn-Beiträge.
- **Revisit stage**: decide (nach der Wahl), ggf. shape bei einer Kombination.

## Hinweis zur Aufteilung

Wählt der Inhaber mehrere Vorschläge, die nicht auf demselben Modell laufen (etwa 1 + 5), sind das
getrennte Vorgänge. Dann meldet diese Session das an „Assess“, statt selbst zu teilen (CLAUDE.md).
Optionen 1 und 2 gelten als ein Vorgang (dasselbe Modell, dieselben Daten).

## If go: Handoff to `/speckit-specify`

- **Problem**: Der Inhaber zeigt UltraTiny bisher an Chemie, außerhalb seines Fachgebiets Mobility,
  und das Projekt gilt als „Sprachmodell auf einem Chip“. Gesucht ist ein Mobility-PoC, der
  generative KI im weiteren Sinn zeigt: Das Modell erzeugt Folgen, die keine Texte sind.
- **Chosen approach**: Option 3 aus `concept.md`, **Fahrprofil-Generator** auf der NodeMCU (ESP8266).
  Das Modell lernt Geschwindigkeitsverläufe (z. B. 1 Token pro Sekunde, Geschwindigkeitsklasse in
  festen km/h-Stufen) aus einem offenen Datensatz und erzeugt auf Knopfdruck bzw. Konsolenbefehl einen
  neuen, plausiblen Fahrzyklus. Ein Start-Token steuert die Art (etwa Stadt, Landstraße, Autobahn,
  sofern sich die Fahrten so einteilen lassen). Ausgabe über die serielle Konsole als Zahlenfolge
  und einfache Text-Kurve. PC-Referenz erzeugt bei gleichem Seed dieselbe Folge (Constitution III).
  Daten: **comma2k19** (MIT; ca. 33 Stunden Autobahn-Pendelfahrten in Kalifornien, CAN-Geschwindigkeit,
  GNSS, IMU), weitere offene Quellen nur mit notierter Lizenz in `DATA_LICENSES.md`. Recherche:
  `research/2026-12-mobility/02-generative-ki.md` (Vorschlag 3), Notizen `notes/genai/`.
- **In scope / out of scope**: In: Datenaufbereitung (Fahrten → Token-Folgen), Training auf CPU bzw.
  Spark, Export, Board-Firmware-Befehl zum Erzeugen, PC-Referenz mit Parität, Gütemaß gegen echte
  Fahrten und gegen eine Markov-Ketten-Baseline, Demo auf dem Board, Messbericht. Out: eigene
  Messfahrten; ESP32-S3; Echtzeit-Sensoranbindung; Kompression und Überraschungs-Alarm (Optionen 1/2,
  späterer Ausbau auf demselben Modell); Ladesäule (5); Freitext → Befehl (6); Regelwissen (7);
  Wechsel des Demo-Themas Chemie oder der Baseline `chemie-nodemcu`; Budget-Erhöhungen.
- **Success metrics**:
  - Erzeugte Zyklen statistisch nahe an echten (Testfahrten, nicht trainiert): Verteilung von
    Geschwindigkeit und Beschleunigung, Stillstandsanteil, mittleres v·a, Länge der Halte; Abstand
    kleiner als der einer Markov-Kette erster Ordnung, über der Rauschschwelle (3 Seeds, Spec 007).
    Literaturziel zur Orientierung: unter 10 % relative Abweichung der Kennwerte.
  - Physikalisch plausibel: keine Beschleunigung außerhalb fester Grenzen (Anteil ≤ 1 %).
  - Läuft auf der NodeMCU im Budget (Roadmap-Regel 4): RAM-Arena ≤ 35 KB, Flash-Grenzen; Zeit für
    einen 60-s-Zyklus gemessen (Erwartung ca. 12 s bei ca. 5 Token/s).
  - Parität: gleiche Folge auf PC und Board bei gleichem Seed.
- **Carried-forward open questions**:
  - Token-Darstellung: Geschwindigkeitsklassen als Zeichen im bestehenden Alphabet (UTNY speichert pro
    Token einen Codepunkt) oder neues Vokabular-Feld? Wenn ein Format sich ändert, Versionsnummer und
    Paritätsvektoren mitziehen (Constitution IV, Development Workflow). Am Code prüfen.
  - Fahrtarten: comma2k19 ist überwiegend Autobahn-Pendelverkehr. Reicht das für Steuerung per
    Start-Token, oder braucht es einen zweiten offenen Datensatz (Stadtfahrten; Lizenz prüfen)?
  - Auflösung: 1 Hz und 1 km/h, oder gröber (z. B. 2-s-Schritte, 2-km/h-Stufen) für Tempo?
  - Themenunabhängigkeit (Roadmap-Regel 6): nichts Fahrprofil-Spezifisches im Runtime-Code; das
    Thema steckt in Daten und Konfiguration.
  - Wie passt das zum Benchmark aus Spec 007 (eigene Suite mit eigenen Kennzahlen statt F1–F9)?
  - Späterer Ausbau zu Optionen 1/2 (Kompression, Überraschung) auf demselben Modell, wenn der
    Generator trägt.
  - Spec-Nummer: 014 ist bei „Features“ für Mobility reserviert; die alte Übergabe (Regelwissen) ist
    ersetzt.
