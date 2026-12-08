# Concept: Generative KI für Mobility auf dem Chip

- **Slug**: mobility-domain
- **Created**: 2026-12-08 (überarbeitet nach Rückmeldung des Inhabers: mehrere Vorschläge, GenAI
  allgemein)
- **Recommended option**: Option 3 (Fahrprofil-Generator), gewählt vom Inhaber; Favoriten der Recherche waren 1 + 2

Grundlage: [`research/2026-12-mobility/02-generative-ki.md`](../../../research/2026-12-mobility/02-generative-ki.md).
Alle Vorschläge nutzen dasselbe Prinzip: Das Modell sagt das nächste Token voraus; das Token ist kein
Buchstabe, sondern ein Mobilitätsereignis.

## Options

### Option 1: Funk-Kompressor für LoRa-Tracker

- **Sketch**: Ein Tracker an Lastenrad, Palette oder Paket. Das Modell sagt die nächste Position
  voraus (Gitterzelle oder Delta plus Zeitklasse), ein arithmetischer Kodierer schreibt nur die
  Abweichung. Im Backend dekodiert dasselbe Modell bitgenau. Gezeigt wird: wie viele Fixes in ein
  51-Byte-LoRa-Paket passen, gegen Rohdaten, Bit-Packing, LZ4, Heatshrink.
- **Daten**: comma2k19 (MIT), eigene Fahrten auf der Demo-Route.
- **Appetite**: medium (arithmetischer Kodierer, bitgenaue Integer-Wahrscheinlichkeiten).
- **Trade-offs**: Am neuesten (verlustfrei neuronal auf MCU nicht gefunden), am besten messbar,
  spricht Flotten- und IoT-Budgets an; nutzt die Roadmap (Spec 013 Mischer = Context Mixing). Opfert:
  wenig „sichtbare“ KI, die Demo ist eine Zahl.
- **Rabbit holes**: eine einzige abweichende Wahrscheinlichkeit zerstört die Nachricht; Kompression
  auf fremden Routen; Token-Vokabular evtl. Formatänderung (UTNY).

### Option 2: Überraschung als Alarm

- **Sketch**: Das Modell kennt nur Normalfahrt und zeigt live eine Überraschungskurve (negative
  Log-Likelihood). Varianten: E-Bike-Akku (1 Hz), CAN-Log als Replay, Scooter-Bewegung, Schienen-
  Vibration. Kein Training auf Fehlern nötig.
- **Daten**: comma2k19 (MIT) für Normalfahrt, HCRL Car-Hacking (akademisch) für Angriffe; Akku und
  Schiene nur mit eigenen Messungen.
- **Appetite**: medium.
- **Trade-offs**: Sichtbarer Live-Effekt, F1 direkt mit CAN-BERT vergleichbar, gleiches Modell wie
  Option 1 (viele Bits = viel Überraschung). Opfert: CAN nur als Replay; IMU/Vibration braucht
  Merkmal-Token oder ESP32-S3.
- **Rabbit holes**: Echtzeit-Anspruch am CAN-Bus; Datenbeschaffung für Akku/Schiene.

### Option 3: Fahrprofil-Generator

- **Sketch**: Knopf „Stadtbus / Überland / Berufsverkehr“, das Board zeichnet ein neues
  Geschwindigkeitsprofil Sekunde für Sekunde. Variante: Leihrad lädt nur erzeugte statt echte Fahrten
  hoch (Datenschutz).
- **Daten**: comma2k19 (MIT), Citi Bike.
- **Appetite**: small.
- **Trade-offs**: Einfach, sehr „generativ“, schnell sichtbar. Opfert: Fachpublikum sieht schnell
  Spielerei, Nutzen (Testdaten, Prüfstand, Datenschutz) muss benannt werden.
- **Rabbit holes**: Gütemaß für erzeugte Zyklen.

### Option 4: Nächster Halt / nächste Abbiegung

- **Sketch**: Fahrradcomputer ohne Karte ahnt die nächste Abbiegung; Leihrad-Station ahnt das Ziel;
  Bus-Knoten ahnt nächsten Halt und Haltezeit. Top-3 mit Wahrscheinlichkeit.
- **Daten**: Citi Bike, DELFI-GTFS (CC BY 4.0), eigene Routen.
- **Appetite**: small.
- **Trade-offs**: Leicht verständlich, strukturell das heutige Modell mit anderem Vokabular. Opfert:
  wenig neu; muss die Markov-Kette sichtbar schlagen.
- **Rabbit holes**: „Kann das nicht eine Tabelle?“

### Option 5: Code wird Klartext (Ladesäule erklärt sich)

- **Sketch**: Wallbox oder Ladesäule liest OCPP-Ereignisse und schreibt einen Satz („Fahrzeug hat bei
  80 % gestoppt – Grenze im Fahrzeug“). Zahlen kommen aus einer Tabelle, das Modell formuliert.
  Variante ÖPNV: Störungscode → Fahrgasttext.
- **Daten**: kein offener OCPP-Datensatz; eigene Wallbox-Logs, OCPP-Simulator oder eigene Paare.
- **Appetite**: medium bis large (Daten fehlen).
- **Trade-offs**: Größter Wow-Effekt (jeder siebte Ladevorgang scheitert, Bündnis 11/2026). Opfert:
  Textqualität eines 0,6M-Modells; ohne echte Logs wirkt es gestellt.
- **Rabbit holes**: Datenbeschaffung; mehrsprachig passt nicht ins Flash; Sprachausgabe nur ESP32-S3.

### Option 6: Freitext wird Befehl (LoRa-Bericht)

- **Sketch**: „Tank leer A7 km 120“ → 20-Byte-Störungsbericht mit Code, Ort, Dringlichkeit; eine
  Grammatik-Maske lässt nur gültige Ausgaben zu. Variante: „Wie komme ich zum Hbf?“ → Befehl →
  Fahrplan im Flash.
- **Daten**: eigene Paare (MIT), GTFS.
- **Appetite**: medium.
- **Trade-offs**: Nutzt Spec-009-Vorarbeit (Lexikon, Tippfehler) und Ideenspeicher
  (grammatik-beschränkte Ausgabe). Opfert: „Reicht nicht ein Formular?“
- **Rabbit holes**: Wert zeigt sich erst bei freier, fehlerhafter Eingabe.

### Option 7: Regelwissen-Auskunft (erste Fassung)

- **Sketch**: Faktenthema „Wer darf was womit wie schnell?“ (Kleinfahrzeuge, Führerscheinklassen,
  Tempolimits, EU-Fahrzeugklassen), unter 300 Fakten, ohne Codeänderung.
- **Appetite**: small. Übergabe an Spec 014 lag bereits vor (angehalten).
- **Trade-offs**: Sofort machbar, prüfbar. Opfert: kaum „generativ“, dem Inhaber zu eng.

### Option 8: Nichts bauen

- Chemie bleibt. Kein Aufwand, aber kein Mobility-Schaufenster.

## Recommendation

Keine Festlegung ohne den Inhaber; er hat ausdrücklich eine Auswahl verlangt. Favoriten der
Recherche:

1. **Option 1 + 2 als ein PoC** („ein Modell, zwei Funktionen“): dasselbe Modell auf denselben
   Fahrdaten komprimiert die Telemetrie und meldet Überraschung. Am neuesten, am besten messbar,
   passt zur heutigen Hardware und zur Roadmap (011–013).
2. **Option 5** als Wow-Thema, wenn eigene Wallbox-Logs möglich sind.
3. **Option 3 oder 4** als schneller Einstieg (small), der das Vokabular-Prinzip zeigt.

## Out of Scope (für alle Optionen)

- Live-Daten aus dem Netz zur Laufzeit; Echtzeit am CAN-Bus; Produktreife.

## Assumptions to Validate

- Neue Token-Vokabulare (Gitterzellen, Geschwindigkeitsklassen, Haltestellen, CAN-IDs) gehen ohne
  Bruch der Roadmap-Regel 6 (themenunabhängig); ob UTNY dafür ein neues Feld braucht, ist am Code zu
  prüfen.
- Bitgenaue ganzzahlige Wahrscheinlichkeiten auf PC und Board sind mit der heutigen int8-Runtime
  erreichbar (Parität ist bitgenau für Logits; der Kodierer braucht zusätzlich eine feste
  Ganzzahl-Softmax).
- 1-Hz-Daten mit 2–3 Token pro Wert bleiben unter ca. 5 Token/s.
- Ein Training auf comma2k19 oder eigenen Fahrten ist auf der CPU bzw. dem Spark machbar.
