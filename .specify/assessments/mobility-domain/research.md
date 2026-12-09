# Idea Research: Domäne Richtung Mobility

- **Slug**: mobility-domain
- **Created**: 2026-12-08
- **Evidence confidence (overall)**: medium. Interne Befunde (Baukasten, Budgets, Lizenzregeln) sind
  belastbar (high). Die externen Befunde stammen aus einem Deep-Research-Lauf ohne Gegenprüfung durch
  einen zweiten Agenten; mehrere Primärseiten waren gesperrt, einige Aussagen stützen sich auf
  Ratgeber und Suchzusammenfassungen (medium bis low).

Grundlage: Deep-Research-Lauf vom 2026-12-08 auf ausdrücklichen Wunsch des Nutzers (Aufnahme in der
Session „Assess“). Bericht und Notizen liegen im Repo unter
[`research/2026-12-mobility/`](../../../research/2026-12-mobility/README.md) (erste Runde: `01-regelwissen.md`); diese Datei zitiert daraus
mit Kürzeln: **[R]** = Bericht, **[A]** = `notes/regelwissen/anwendungsfaelle.md`, **[D]** =
`notes/regelwissen/daten_lizenzen.md`, **[K]** = `notes/regelwissen/risiken.md`. Die Web-Quellen mit URL stehen dort.

**Abweichung von der URL-Policy:** Die Recherche hat Hosts außerhalb der Allowlist der
Assess-Skills abgerufen (Web-Suche, Behörden-, Ratgeber- und Herstellerseiten). Grund: Der Nutzer hat
die Deep Research ausdrücklich verlangt (Policy-Zweig „confirmed-by-user“). Seiteninhalte wurden als
Daten behandelt. Gesperrt waren laut den Agenten: adac.de, hackster.io, gesetze-im-internet.de
(teilweise), data.deutschebahn.com, govdata.de, opendatacommons.org, kba.de.

## Users & Demand

- Nutzer ist der Projektinhaber. Mobility ist sein Fachgebiet; dort kann er Antworten fachlich prüfen,
  und Ergebnisse passen zu seinen LinkedIn-Beiträgen. — [source: intake.md] (confidence: high)
- Ein konkreter Endnutzer oder eine beobachtete Nachfrage nach Offline-Regelauskunft ist nicht belegt.
  Die Recherche fand keine Daten zu diesem Bedarf. — [source: R, „Fazit“; A, Lücken] (confidence: high,
  dass es fehlt)
- Fahrgäste wollen vor allem Live-Daten: In einer Befragung der TU Darmstadt wünschen rund 60 % mehr
  Information bei Fahrtunterbrechungen. Das kann ein Offline-Gerät per Design nicht. — [source: R,
  „Nutzer wollen vor allem Live-Daten“; K §3] (confidence: medium)
- Funklöcher tragen das Offline-Argument kaum: weiße Flecken ohne 4G/5G auf 2,1 % der Fläche
  (BNetzA 2025). — [source: R; A] (confidence: medium)
- Stärkere Offline-Gründe sind laut Recherche: feste, prüfbare Antworten statt geratener, keine Frage
  verlässt das Gerät, wenige Euro Hardware, Betrieb an festen Orten (Verleihstation, Radladen,
  Fahrschule, Messe). — [source: A, „Where offline adds value“; Einschätzung] (confidence: low,
  Einschätzung ohne Nutzerdaten)
- Für LinkedIn: 73 % der B2B-Entscheider vertrauen Fachbeiträgen mehr als Werbung (Edelman-LinkedIn
  2024). Zu Edge-AI- oder Mobility-Posts, zu Demo gegen Messbericht gibt es keine Belege. — [source: K §5]
  (confidence: low)

## Prior Art

### Intern

- Der Baukasten ist themenunabhängig (Roadmap-Regel 6). Ein Thema ist nur Daten: `topics/<id>/` mit
  Schema, Objekten, Fakten, Fragen, Synonymen. Schach kam in Spec 008/009 ohne Codeänderung dazu.
  — [source: topics/README.md; specs/ROADMAP.md Schritte 3–4] (confidence: high)
- Größenordnungen: Chemie hat F7 = 3.145 Fakten in 23.420 B (7,45 B pro Fakt); Schach hat 38
  Faktenzeilen zu 9 Objekten. — [source: specs/ROADMAP.md Schritt 3; topics/schach/] (confidence: high)
- Schach als Fragen-Thema: F1 70,7 %, F8 82,4 %, Ziel 85 % (SC-006) noch verfehlt; mehr Frageformen
  sind der nächste Schritt. Ein kleines Thema ist also nicht automatisch leicht. — [source:
  specs/ROADMAP.md Schritt 4] (confidence: high)
- Messbasis: Die Baseline `chemie-nodemcu` und die Benchmark-Suiten (`bench/suites/chemie`, `schach`,
  `allgemein`) hängen an Chemie und Schach. Spec 007 FR-001: eine Suite pro Thema; jede neue Suite
  läuft ohne Änderung der Benchmark-Logik. — [source: bench/suites/; specs/007-benchmark-kpi-bericht/spec.md
  FR-001/002] (confidence: high)
- Offene Arbeit hängt an Chemie: 006 (`chemie-hybrid`), 008 und 009 warten auf Spark- und Board-Läufe
  mit Chemie. — [source: specs/ROADMAP.md Schritte 2–4] (confidence: high)
- Lizenzregel: erlaubt sind `own`, `computed`, `wikidata` (CC0), `llm` (nur Fragen), `public-domain`.
  Daten mit unklarer Lizenz sind verboten (Constitution IV). CC BY 4.0 oder DL-DE-BY 2.0 stehen nicht
  auf der Liste. — [source: DATA_LICENSES.md; .specify/memory/constitution.md IV] (confidence: high)
- Der Ideenspeicher nennt Sensordaten nur im Zusammenhang mit eigener Hardware (FPGA, Tiny Tapeout).
  — [source: specs/ROADMAP.md, Ideenspeicher; research/2026-11-hardware/] (confidence: high)

### Extern

- Offline-Assistenten im Auto laufen auf Head-Units mit großen Modellen (Cerence CaLLM Edge 3,8 Mrd.
  Parameter; AWS-Beispiel TinyLlama ca. 637 MB), nicht auf Mikrocontrollern. — [source: R, „Prior Art“]
  (confidence: medium)
- Nächstes Analogon: „TinyGPT at the Edge“ beantwortet Fragen zum Fahrzeughandbuch auf ESP32/Pico; auf
  dem Pico über 200 s pro Antwort. arXiv-Kennung unbestätigt. — [source: A; R] (confidence: medium)
- ESP8266-Projekte im Verkehr sind fast nur Abfahrtsanzeigen mit WLAN-Abruf. Ein Offline-Frage-Antwort-
  Gerät für Verkehrsregeln wurde nicht gefunden. — [source: A; R] (confidence: medium; „nicht gefunden“
  ist kein Beweis für „gibt es nicht“)
- BVG-Versuch 2018/19: sprechendes Fahrzeug mit App funktionierte besser als sprechende Haltestelle.
  — [source: A] (confidence: low)

## Market & Context

- Kandidaten nach Eignung (Rangliste aus [R], Einschätzung der Recherche):

  | Rang | Fall | Umfang | Daten, Lizenz | Hauptrisiko |
  |---|---|---|---|---|
  | 1 | Kleinfahrzeuge (Pedelec, S-Pedelec, E-Scooter, Mofa, Moped, Lastenrad) | ca. 60 Fakten | eKFV, StVO, FeV: gemeinfrei (§ 5 UrhG) | eKFV-Novelle ab 01.03.2027 |
  | 2 | Führerscheinklassen | ca. 100 Fakten | FeV: gemeinfrei | EU-Richtlinie 2025/2205, Übergang bis ca. 2030 |
  | 3 | Tempolimits Fahrzeugart × Straßenart | ca. 40 Fakten | StVO § 3: gemeinfrei | Wortlaut nicht geprüft |
  | 4 | EU-Fahrzeugklassen M/N/O/L | ca. 100 Fakten | VO (EU) 2018/858 | L-Klassen nicht verifiziert |
  | 5 | Verkehrszeichen (Nummer → Bedeutung) | 500–1.000 Fakten | StVO Anlagen: gemeinfrei | Zeichen sind visuell |
  | 6 | Ladestecker | ca. 45 Fakten | eigene Fakten | Quellen widersprechen sich bei kW |
  | 7 | Reifenkennzeichnung | ca. 100 Fakten | eigene Fakten | Codes wie „91V“ im Parser |
  | 8 | Warn- und Kontrollleuchten | ca. 150 Fakten | eigene, generische Fakten | Haftung, modellspezifisch |
  | 9 | Wikidata-Objekte (Flughäfen, Fernbahnhöfe) | Hunderte+ | CC0 | wenig Nutzen |
  | 10 | Bahnhöfe einer Region | ca. 500 Fakten | DB: CC BY 4.0 | heute nicht erlaubt |
  | 11 | Bußgeld-Teilmenge | ca. 90 Fakten | BKatV: gemeinfrei | Haftung, Novellen, Objekt ist eine Situation |
  | 12 | ÖPNV, Fahrplan, Ticketpreise, E-Auto-Modelle | – | teils CC BY, teils unklar | Live-Daten, häufige Änderung |

  — [source: R, Rangliste; A] (confidence: medium für Fakten, low für die Reihenfolge)
- Die Recherche empfiehlt Rang 1–3 (plus 4) als Paket „Wer darf was womit wie schnell?“: gemeinsames
  Objekt Fahrzeugtyp, Beziehungen als Regeln (Führerschein, Mindestalter, Helm, Tempo, Radweg), unter
  300 Fakten, ca. 2 KB. — [source: R; A] (confidence: medium)
- Aktueller Anlass: eKFV-Novelle verkündet am 06.02.2026, Rest gilt ab 01.03.2027. Ein Ratgeber
  (PC-Welt) verwechselt die Pflichten beim S-Pedelec. — [source: R, „Kleinfahrzeuge“] (confidence:
  medium)
- Kosten des Nichtstuns: Chemie bleibt Demo-Thema; der Nutzer kann Ergebnisse fachlich weniger gut
  beurteilen und schlechter zeigen. Für die Technik ändert sich nichts. — [source: intake.md; ASSUMPTION]
  (confidence: medium)

## Data & Constraints

- Budget: Das Paket mit ca. 300 Fakten braucht ca. 2 KB Wissen; Chemie braucht 23 KB. Budget ist kein
  Engpass; Lizenz und Aktualität sind es. — [source: R, „Eigene Rechnung zur Kapazität“] (confidence: high)
- Lizenzklar nach heutiger Liste: Gesetze und Verordnungen (§ 5 Abs. 1 UrhG), Wikidata (CC0), eigene
  Fakten. DIN- und IEC-Normen sind private Normwerke und nicht frei (§ 5 Abs. 3). — [source: R, D]
  (confidence: medium; Wortlaut § 5 UrhG über Sekundärquellen, Rechtslage keine Rechtsberatung)
- CC BY 4.0: DB-Stationsdaten (nur über Drittquelle bestätigt), DELFI-GTFS, Ladesäulenregister (BNetzA
  widersprüchlich: CC BY 4.0 vs. CC BY-ND im Impressum), Eurostat. DL-DE-BY 2.0: Destatis. Beide wären
  mit einem MIT-Binary samt NOTICE vereinbar, stehen aber nicht in `DATA_LICENSES.md`. — [source: D; R]
  (confidence: medium)
- OSM (ODbL): Ein Image aus Tripeln ist sehr wahrscheinlich eine abgeleitete Datenbank; Share-alike
  würde greifen. Meiden. KBA und BASt: keine benannte offene Lizenz gefunden, also tabu. — [source: D]
  (confidence: medium)
- Änderungstakt: Fahrplan Tage bis Wochen (DELFI-Version ca. 7 Wochen gültig), Deutschlandticket
  jährlich (66,80 € ab 01.01.2027, seit 09/2026 indexiert), Bußgelder alle paar Jahre mit Sprüngen
  (Formfehler 2020, Neufassung 09.11.2021), Führerscheinregeln in mehrjährigen Übergängen. Definitionen
  sind am stabilsten. — [source: K §1; R] (confidence: medium)
- Haftung: § 23 Abs. 1a StVO verbietet die Bedienung elektronischer Geräte während der Fahrt (Gerichte
  zählen Navi und Navi-Fernbedienung dazu). Produkthaftungsrichtlinie (EU) 2024/2853 erfasst Software
  ab 09.12.2026; Open Source außerhalb einer Geschäftstätigkeit ist ausgenommen. Ob das deutsche Gesetz
  verabschiedet ist, ist offen. — [source: K §2; R] (confidence: medium)
- Sensor- und Fahrzeugdaten: Der ESP8266 hat keinen CAN-Controller (allgemeines Wissen, nicht belegt);
  CAN bräuchte Zusatzhardware. Sensordaten sind zeitabhängig und passen nicht in eine Faktentabelle.
  Einzige Brücke: statische Tabelle wie Fehlercode-Bedeutungen. — [source: K §4; R] (confidence: medium)
- Fragen-Seite: Fragen zu Regeln haben andere Formen als zu Chemie („Darf ich mit 15 …?“, „Braucht ein
  S-Pedelec …?“ → ja/nein). Ob Lexikon und Ansichten aus Spec 009 Ja/Nein-Fragen und Zahlenbereiche
  (Alter, Geschwindigkeit) tragen, ist ungeprüft. — [ASSUMPTION, aus topics/schach/schema.toml: Typen
  `int`, `text`, `enum`] (confidence: low)

## Evidence Against the Idea

- **Live-Daten sind, was Mobility-Nutzer wollen.** Das Gerät kann sie nicht liefern. Der Wert ist Demo
  und Prüfbarkeit, nicht Alltagsnutzen. — [source: K §3; R]
- **Daten veralten.** Ein Gerät vom Dezember 2026 ist bei den Kleinfahrzeugen ab 01.03.2027 teilweise
  veraltet. Jeder Fakt braucht Stand-Datum und Rechtsgrundlage; das UTKI-Format hat dafür heute kein
  Feld (nur `source`). — [source: K §1; topics/README.md] (confidence: medium für das fehlende Feld,
  nicht im Format-Vertrag geprüft)
- **Haftung bei Rechtsauskunft.** Bußgelder, Grenzwerte und Warnleuchten haben das größte
  Schadenspotenzial bei falschen oder alten Werten. — [source: K §2; R]
- **Primärquellen ungeprüft.** § 3 StVO, § 6 FeV, die DB- und KBA-Lizenzseiten und der ODbL-Text wurden
  nicht im Original gelesen. — [source: R, „Grenzen der Quellen“]
- **Messbasis hängt an Chemie.** Ein Wechsel des Demo-Themas würde die Vergleichbarkeit mit
  `chemie-nodemcu` und die offenen Läufe aus 006/008/009 berühren. — [source: specs/ROADMAP.md]
- **Kleines Thema = wenig Wissen.** 300 Fakten sind weniger als ein Zehntel von Chemie; die Demo zeigt
  dann eher Fragen-Verstehen als Wissensdichte (F7, R5). — [ASSUMPTION aus den Größen] (confidence: medium)
- **Keine Nachfrage belegt.** Es gibt keinen Beleg, dass jemand Offline-Regelauskunft braucht. —
  [source: R, Fazit]

## Gaps & Open Questions

- [NEEDS CLARIFICATION: Ersetzt Mobility Chemie als Demo-Thema, kommt es als drittes Thema dazu oder
  ersetzt es Schach als Testthema? (aus intake)]
- [NEEDS CLARIFICATION: Soll `DATA_LICENSES.md` um CC BY 4.0 / DL-DE-BY 2.0 mit NOTICE erweitert
  werden? Ohne das bleiben DB-Stationen, Destatis und Ladesäulen außen vor.]
- [NEEDS CLARIFICATION: Sollen Rechtsfolgen (Bußgeld, Promille-/THC-Grenzwerte) bewusst ausgeschlossen
  werden? Die Recherche spricht dafür.]
- [NEEDS CLARIFICATION: Braucht jeder Fakt ein Stand-Datum im Image (Formatänderung UTKI) oder reicht
  ein Stand-Datum pro Thema in `topic.toml` und in der Begrüßung?]
- Primärprüfung offen: § 3 StVO, § 6 FeV, eKFV-Novelle 2026, Lizenzseiten DB/KBA/ODbL.
- Sensor- und Fahrzeugdaten sind laut Recherche ein eigener Vorgang (anderes Datenmodell, andere
  Hardware), nicht Teil dieses Themenwechsels.

## Zweite Runde: generative KI allgemein (2026-12-08)

Rückmeldung des Inhabers nach der ersten Fassung: zu eng. „Erstmal würde ich mich frei machen davon,
dass wir hier mit einem Sprachmodell arbeiten. Wir wollen eher genereller GenAI nutzen … ich habe
erwartet, dass du mir mehrere Vorschläge machst. Das hier ist ein PoC. Nichts ist rechtlich
problematisch.“ Haftung und Rechtsfolgen sind damit kein Kriterium mehr; Datenlizenzen werden nur
noch notiert (Constitution IV bleibt: Quelle und Lizenz aufschreiben).

Zweiter Deep-Research-Lauf: [`02-generative-ki.md`](../../../research/2026-12-mobility/02-generative-ki.md),
Notizen unter `notes/genai/` (Kürzel **[G]** = Bericht).

- **Kernbefund:** Das Modell ist eine Vorhersage-Maschine für Token-Folgen. Ein Token kann ein
  Zeichen sein, aber auch eine Geschwindigkeitsklasse, Haltestelle, Gitterzelle, CAN-ID oder ein
  Fehlercode. Mit derselben Fähigkeit: verlustfrei komprimieren, Überraschung als Alarm, Fahrten
  erzeugen, nächsten Halt vorhersagen, Codes ↔ Text übersetzen. — [source: G] (confidence: high als
  Prinzip, Delétang et al. ICLR 2024)
- **Lücke:** Mobilitätsdaten als Token-Folgen sind Forschungsstand (CAN-BERT, TrajGPT, MobilityGPT),
  eine Umsetzung auf einem Mikrocontroller für wenige Euro fand die Recherche für keinen der Fälle.
  Verlustfreie neuronale Kompression auf einem MCU ebenfalls nicht. — [source: G; notes/genai/*]
  (confidence: medium; „nicht gefunden“ ist kein Beweis)
- **Hardware-Faustregel:** bei ca. 5 Token/s passen Ströme mit ≤ 1 Wert/s (GPS, Akku, Haltestellen).
  IMU/Vibration (50–100 Hz) brauchen Merkmal-Token oder ESP32-S3. CAN in Echtzeit nicht: 37 µs pro
  Frame gegen 200 ms pro Token. — [source: G] (confidence: medium)
- **LoRaWAN:** max. 51 Byte Nutzlast bei langsamen EU868-Datenraten, TTN 30 s Sendezeit pro Tag;
  Tracker 10 Jahre bei 1 Fix/Tag, ca. 2 Jahre bei 1 Fix/Stunde. — [source: G] (confidence: medium)
- **Laden:** 86 % Ladeerfolg (P3), also scheitert etwa jeder siebte Vorgang; Bündnis für
  Ladequalität im November 2026. — [source: G] (confidence: medium)
- **Datensätze:** comma2k19 (MIT; CAN, GNSS, IMU), Citi Bike („for any lawful purpose“), GeoLife
  (nicht-kommerziell), HCRL Car-Hacking (akademisch, keine formale Lizenz), DELFI-GTFS (CC BY 4.0).
  Für OCPP-Logs, Akku- und Schienendaten kein offener Datensatz mit belegter Lizenz. — [source: G]
  (confidence: medium)
- **Projektbezug:** Verlustfreie Kompression braucht bitgleiche ganzzahlige Wahrscheinlichkeiten auf
  PC und Board (Constitution III ist dafür schon ausgelegt, Paritätstests sind bitgenau). Der geplante
  Pfad aus Spec 013 (Hash-n-Gramme im Flash plus Mischer) ist Context Mixing, also
  Kompressionstechnik. Neue Token-Vokabulare (Haltestellen, Geschwindigkeitsklassen) könnten UTNY
  ändern; nicht am Code geprüft. — [source: G; specs/ROADMAP.md Schritt 8; constitution III]
  (confidence: medium)

Die sieben Vorschläge mit Szene, Daten, Hardware, Messgröße, Demo-Satz und Risiko stehen in [G] und
in `concept.md`.

## Dritte Runde: lesbarer Text auf dem Chip (2026-12-09)

Entscheidung des Inhabers am Morgen danach: „Der Punkt des PoCs ist ja, dass wir ein LLM haben, also
lesbaren Text auf einem MCU ausgeben. Das war auf LinkedIn auch der Knaller … das sollten wir
beibehalten, aber eben Mobilitäts-Domain, bitte da nochmal 5 Ideen recherchieren.“ Der
Fahrprofil-Generator aus Runde 2 erzeugt keinen Text und ist damit überholt.

Dritter Deep-Research-Lauf: [`03-text-auf-dem-chip.md`](../../../research/2026-12-mobility/03-text-auf-dem-chip.md),
Notizen unter `notes/text/` (Kürzel **[T]**).

- **Wo kurzer Text heute entsteht:** Störungsinfos nach VDV 736 (deutsche Form von SIRI-SX) mit
  Ursache, Auswirkung, Empfehlung; DB-Sofortprogramm mit 50 Mio. € bis 2027 und KI-Assistentin
  Kiana (dass Texte generativ formuliert werden, ist nicht belegt); DB Regio übersetzt Fahrgastinfos
  mit SUMM AI in Leichte Sprache; Ladesäulen zeigen oft nichtssagende Meldungen zu OCPP-Codes;
  Fahrerfeedback aus Telematik (Braun/Reiter 2015, DrivingBeacon 2022) verbessert Fahrverhalten. —
  [source: T] (confidence: medium, teils Such-Auszüge)
- **Was ein 0,6M-Modell gut schreibt:** kurze, formelhafte Sätze aus einem Datensatz (60–150
  Zeichen, geschlossenes Vokabular); Zahlen und Namen über Platzhalter, nie frei. TinyStories:
  Modelle unter 10M Parametern schreiben in enger Domäne flüssig; Kohärenz ab Breite 128. Greedy
  wiederholt ca. 43 % der n-Gramme, Top-p mit Wiederholungssperre ist Standard. Data-to-Text ohne
  Kopieren erreicht teils nur ca. 20 % Faktentreue. — [source: T; notes/text/tiny_llm_text.md]
  (confidence: medium)
- **Öffentliche Vorbilder:** llama2.c-Ports auf ESP32-S3 mit PSRAM (260K bis 28,9M Parameter),
  englische Kindergeschichten, keine Fragen; slvDev/esp32-ai ca. 253 HN-Punkte. Kein Transformer
  auf ESP8266-Klasse gefunden. Viral machte sie: eine Kontrastzahl, Text, der sich live aufbaut,
  offener Code. — [source: T] (confidence: medium; „nicht gefunden“ ist kein Beweis)
- **Korpus:** synthetisch im TinyStories-Stil mit lokalem Apache-2.0-LLM (Gemma 4, Qwen3,
  gpt-oss), nur Satzrahmen mit Platzhaltern; Fakten aus der Tabelle. Faustregel 1–10 MB
  deduplizierter Text (Hochrechnung, nicht gemessen). Daten: DELFI-GTFS (CC BY 4.0), Wikidata
  (CC0), Gesetze (gemeinfrei), OCPP-Codenamen (Spezifikation CC BY-ND, Erklärungen selbst
  schreiben), Wikipedia/Wikivoyage (CC BY-SA). — [source: T; notes/text/daten_korpora.md]
  (confidence: medium)
- **Projektbezug:** Heute darf ein LLM laut `DATA_LICENSES.md` nur Fragen liefern, keine
  Antworten. Ein synthetischer Satzrahmen-Korpus wäre eine Erweiterung dieser Regel (Fakten bleiben
  aus der Tabelle). — [source: DATA_LICENSES.md] (confidence: high)

## Sources

Alle Web-Quellen mit URL stehen in `research/2026-12-mobility/01-regelwissen.md`, `02-generative-ki.md`, `03-text-auf-dem-chip.md` und `notes/*/*.md`. Policy für
alle: confirmed-by-user (Deep Research ausdrücklich verlangt); gesperrte Hosts: auto-refused durch die
Netzwerk-Allowlist der Umgebung. Wichtigste Hosts: bmv.de, eur-lex.europa.eu, wikidata.org,
bundesnetzagentur.de, destatis.de, transit.land, github.com (allowlisted), wiki.openstreetmap.org,
tu-darmstadt.de, zdfheute.de, lto.de, ihk.de, legal.pwc.de, investors.cerence.com, aws.amazon.com,
docs.espressif.com, usenix.org, test.de, tuebingen.de, huk.de, bussgeldkatalog.org, pcwelt.de.

Interne Quellen: `specs/ROADMAP.md`, `.specify/memory/constitution.md`, `DATA_LICENSES.md`,
`topics/README.md`, `topics/schach/`, `bench/suites/`, `specs/007-benchmark-kpi-bericht/spec.md`.
