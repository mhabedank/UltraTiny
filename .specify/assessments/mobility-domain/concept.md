# Concept: Lesbarer Mobility-Text auf dem Chip

- **Slug**: mobility-domain
- **Created**: 2026-12-08, überarbeitet 2026-12-09 (dritte Fassung)
- **Recommended option**: Idee 1 (Störungs-Anzeiger), vom Inhaber am 2026-12-09 freigegeben und
  geschärft zur persönlichen Störungsauskunft (Fahrt bekannt, 2–3 Störungen, siehe `decision.md`)

## Verlauf

1. Fassung: Regelwissen als Faktenthema (go, dann vom Inhaber als zu eng verworfen).
2. Fassung: sieben GenAI-Vorschläge ohne Textzwang; Inhaber wählte den Fahrprofil-Generator.
3. Fassung (diese): Der Inhaber will den Kern behalten, der auf LinkedIn wirkte: **ein Sprachmodell
   schreibt lesbaren deutschen Text auf dem Mikrocontroller**, nur in der Mobility-Domäne. Der
   Fahrprofil-Generator ist damit überholt. Die zweite Fassung steht in der Git-Historie und in
   `research/2026-12-mobility/02-generative-ki.md`.

Grundlage: [`research/2026-12-mobility/03-text-auf-dem-chip.md`](../../../research/2026-12-mobility/03-text-auf-dem-chip.md).
Gemeinsames Muster aller Ideen: **Die Tabelle weiß, das Modell formuliert, die Prüfung wacht.**
Zahlen und Namen kommen über Platzhalter aus Datensatz oder Faktentabelle; das Modell schreibt den
Satz; eine automatische Prüfung vergleicht jede Zahl und jeden Namen mit dem Datensatz und fällt
sonst auf eine Vorlage zurück. Alle Ideen laufen auf dem ESP8266 (ca. 5 Zeichen/s, ein Satz mit
60–130 Zeichen in ca. 12–26 s).

## Options

### Idee 1: Störungs-Anzeiger (VDV 736 / SIRI-SX)

- **Sketch**: Ein Anzeiger an der Haltestelle oder im Fahrzeug bekommt einen Störungsdatensatz
  (Ursache, betroffene Linie, Abschnitt, Auswirkung, Empfehlung) und schreibt den Fahrgastsatz.
  Derselbe Datensatz gibt zusätzlich eine Fassung in Leichter Sprache.
  Beispiel: „Wegen einer Weichenstörung fährt die S2 zwischen Ostbahnhof und Messe nur alle 20
  Minuten. Bitte nutzen Sie die U4.“
- **Daten**: Schema nach VDV 736; Linien und Haltestellen aus DELFI-GTFS (CC BY 4.0); Satzrahmen
  synthetisch mit lokalem Apache-2.0-LLM.
- **Appetite**: medium.
- **Trade-offs**: Größter Schmerzpunkt im ÖPNV (DB-Programm 50 Mio. €), Textsorte passt fast ideal
  zu einem kleinen Modell; Leichte Sprache zeigt zwei Stile aus einem Datensatz (Argument gegen
  „das kann printf auch“). Opfert: echte Standardsätze waren nicht abrufbar, Korpus muss synthetisch
  entstehen; neuer Eingabeweg (Datensatz statt Frage).
- **Rabbit holes**: Mehrere Störungen in einem Text (zu schwer für das Modell); lange Haltestellennamen
  gegen 104 Zeichen Kontext.

### Idee 2: Ladesäule erklärt den Abbruch

- **Sketch**: Die Säule liest Fehlercode, Ladestand, Leistung und schreibt einen Satz, was passiert ist
  und was zu tun ist. Beispiel: „Laden beendet. Ihr Auto hat bei 80 % gestoppt. Das liegt meist an
  einer Grenze im Fahrzeug, nicht an der Säule.“
- **Daten**: OCPP-Codenamen plus eigene Erklärungen (Spezifikation CC BY-ND); keine offenen Logs,
  Fälle synthetisch.
- **Appetite**: medium bis large.
- **Trade-offs**: Starker Schmerzpunkt (86 % Ladeerfolg, Bündnis 11/2026), griffige Zahl. Opfert:
  ohne echte Logs wirkt die Demo gestellt.
- **Rabbit holes**: Diagnose aus Code-Folgen ist mehr als Formulieren.

### Idee 3: Auskunft-Stele „Wer darf was womit?“

- **Sketch**: Frage → ganzer Antwortsatz aus dem Regelwissen (Kleinfahrzeuge, Führerscheinklassen,
  Tempolimits). Beispiel: „Ein S-Pedelec ist ein Kleinkraftrad. Sie brauchen Klasse AM oder B, einen
  Helm und ein Versicherungskennzeichen.“
- **Daten**: Gesetze (gemeinfrei), Wikidata (CC0), eigene Fakten; Recherche aus Runde 1.
- **Appetite**: small.
- **Trade-offs**: Lexikon, Fragen-Verstehen und Faktentabelle sind schon da; schnellster sicherer
  Start. Opfert: kleinster Wow-Effekt als Textgenerierung (ähnlich der Chemie-Demo).

### Idee 4: Reiseführer an der Strecke

- **Sketch**: Im Regionalbus oder Zug schreibt der Chip zur Position einen Satz über Ort,
  Sehenswürdigkeit oder Fluss. Beispiel: „Gleich überqueren wir den Neckar. Er fließt bei Mannheim
  in den Rhein.“
- **Daten**: Wikidata (CC0) zu Orten entlang einer Linie; GTFS für die Halte.
- **Appetite**: medium (Positionsauslösung, auf dem PoC simuliert).
- **Trade-offs**: Emotional, visuell stark, gute Datenlage. Opfert: geringe Fachrelevanz, viele
  Namen (mehr Vielfalt für das Modell).

### Idee 5: Fahrtbericht und Fahrercoach

- **Sketch**: Am Ende einer Fahrt schreibt der Chip eine Zusammenfassung oder einen Tipp. Beispiel:
  „Drei starke Bremsungen auf der B27. Mehr Abstand spart Sprit und Nerven.“
- **Daten**: comma2k19 (MIT) für Kennwerte; Satzrahmen synthetisch.
- **Appetite**: medium.
- **Trade-offs**: Formelhaft, Flotten-Relevanz, Kontrast zu Strava/Bosch (Cloud). Opfert: wenig neu.

## Recommendation

Wahl beim Inhaber. Favorit der Recherche ist **Idee 1**: lautester Schmerzpunkt, passende Textsorte,
zwei Stile aus einem Datensatz. **Idee 2** als Zweiter. **Idee 3** als schneller Einstieg, auf dem
Idee 1 später aufsetzen kann.

## Out of Scope (für alle Ideen)

- Freie Erfindung von Zahlen und Namen durch das Modell.
- Zusammenfassungen mehrerer Störungen oder Fahrten; freier Dialog.
- Sprachausgabe (braucht ESP32-S3); Live-Daten aus dem Netz zur Laufzeit.

## Assumptions to Validate

- Ein Datensatz als Eingabe (statt einer Frage) lässt sich ohne Formatbruch in die heutige
  Pipeline bringen (etwa als kodierte Eingabezeile vor `<sep>`); am Code prüfen.
- Platzhalter-Tokens aus Spec 009 (UTNY v3) tragen auch Linien, Haltestellen, Prozent, kW.
- 1–10 MB synthetischer Satzrahmen-Text reichen für flüssige Sätze bei 0,6M Parametern (messen mit
  1, 3, 10 MB).
- `DATA_LICENSES.md` wird um LLM-erzeugte Satzrahmen (ohne Fakten) erweitert; heute darf ein LLM nur
  Fragen liefern.
- Satz in 60–130 Zeichen passt mit Eingabe in 104 Zeichen Kontext; sonst Kontext oder Kern (Spec 011/012).
