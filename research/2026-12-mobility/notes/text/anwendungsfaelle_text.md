# Mobility-Anwendungsfälle für Textgenerierung auf dem Mikrocontroller (Stand Dezember 2026)

Rahmen: UltraTiny, rund 0,6 M Parameter, zeichenbasiert, int8, ESP8266, etwa 35 KB RAM, etwa 5 Zeichen/s, Faktentabelle plus Lexikon.
Recherche mit 15 Tool-Aufrufen. Drei Hosts waren im Netz der Session gesperrt und konnten nicht abgerufen werden: tp-info.ch (Schweizer Ereignistexte), mrec.evgo.com (ChargeX MREC) und www.initse.com (INIT-Pressemitteilung). Zu diesen Quellen liegen nur Suchsnippets vor.

## Wo in der Mobilität wird heute kurzer Text automatisch erzeugt? (Produkte, Standards, Paper)

### Takeaway
Generierter Kurztext ist in der Mobilität Alltag: Fahrgastansagen per TTS, Störungsmeldungen nach VDV 736 / SIRI-SX mit standardisierten Satzbausteinen, Übersetzung in Leichte Sprache sowie Data-to-Text-Fahrerfeedback aus Telematik. Fast überall sind das aber Vorlagen oder Cloud-KI. Ein Sprachmodell, das offline auf einem Chip für wenige Euro läuft, fand ich in der Mobilität nirgends.

### Cited Findings
**Fahrgastinformation und Ansagen**
- Moderne Beschallungssysteme erzeugen Durchsagen laut Hersteller automatisiert per TTS, auch mehrsprachig. — [Funkwerk-Broschüre „Fahrgastinformation – Blick auf das große Ganze“](https://funkwerk.com/wp-content/uploads/2025/03/Fahrgastinformation-blick-auf-das-grosse-ganze.pdf)
- In Bremerhaven haben Haltestellen seit 2017 eingebettete TTS-Module mit Lautsprecher und Funktaster, gedacht für Menschen mit Behinderung. Die Kosten gelten als Hemmnis. — [Interreg Europe Good Practice](https://interregeurope.eu/good-practices/integrated-text-to-speech-module-loudspeaker-and-wireless-push-button-at-bus-stops-for-visititors)
- Die ZVV-Richtlinie „Ansagen und Durchsagen im Fahrzeug“ schreibt die Ansage jeder Haltestelle vor. Fremdsprachige Ansagen der nächsten Haltestelle sind grundsätzlich nicht vorgesehen, und Zusatzinformationen durch den Fahrer stehen den Unternehmen frei. — [ZVV](https://www.zvv.ch/content/dam/zvv/stako/fahrzeug/Ansagen%20und%20Durchsagen%20im%20Fahrzeug.pdf)
- Die VRR-Haltestellenrichtlinie 2026 hat ein Kapitel zu automatischen Ansagen am Steig. Der Inhalt wurde nicht abgerufen. — [VRR](https://www.vrr.de/fileadmin/user_upload/pdf/der_vrr/satzungen_richtlinien/VRR_Haltestellenrichtlinie_2026.pdf)
- In OpenStreetMap gibt es ein eigenes Tag für Haltestellen mit Sprachausgabe (`passenger_information_display:speech_output`). — [OSM-Wiki](https://wiki.openstreetmap.org/DE:Key:passenger_information_display:speech_output)
- INIT beschreibt KI-gestützte Übersetzungen von Leitstellen-Nachrichten über den Bordrechner. Das stammt aus einem Suchsnippet, die Broschüre selbst wurde nicht gelesen. — [INIT-Prospekt „Driven by smart intelligence“](https://www.initse.com/fileadmin/user_upload/Content/PDFs/Prospekt_Driven_by_smart_intelligence_de.pdf)
- INIT hat bei DB Regio Bus Baden-Württemberg ein System für automatisiertes Störungsmanagement und automatisierte Fahrgastinformation eingeführt (Pressemitteilung 2025). Die Seite war gesperrt, Details fehlen. — [INIT-Pressemitteilung](https://www.initse.com/ende/news-resources/knowledge-database/press-releases/2025/automated-incident-management-and-passenger-information-system-for-db-regio-bus-baden-wuerttemberg/)
- IVU.cockpit auf der IVU.box „informiert die Fahrgäste“. Wie die Ansagen erzeugt werden, ist nicht öffentlich beschrieben. — [IVU-Imagebroschüre](https://www.ivu.de/fileadmin/ivu/09_PDF/Broschueren/IVU-Imagebroschuere.pdf)

**Störungsmeldungen (Standards)**
- VDV 736 („Umgang mit Störungsmeldungen“) ist die deutsche Ausprägung der europäischen SIRI-SX-Schnittstelle und besteht aus den Teilen 736-1 und 736-2. — [VDV 736 / SIRI-SX, Schweizer Realisierungsdokument](https://www.fahrplanentwurf.ch/sites/default/files/2023-11/siri-sx_vdv736_v580_ems-ski_v2.1_deu.pdf); [GitHub blic-mw/UMS](https://github.com/blic-mw/UMS)
- Die Schweizer Branche (BS-KI) veröffentlicht einen Anhang „Ereignistexte“ mit Standardsätzen, die nach den Meldungselementen von VDV 736 gegliedert sind (Ursache, Auswirkung, Empfehlung). Aktuell ist V2 von Januar 2025. Das ist ein kontrollierter Satzbaukasten, also ein ideales Trainingskorpus. Das PDF war gesperrt, Beispielsätze liegen nicht vor. — [BS-KI Anhang 1 Ereignistexte V2](https://tp-info.ch/sites/default/files/2025-01/BS-KI_Anhang1_Ereignistexte_V2.pdf)

**Deutsche Bahn und KI**
- Die DB hat das Sofortprogramm „Bessere Kundenkommunikation“ gestartet: 50 Mio. € bis Ende 2027 für IT, eine neue Info-App und die KI-Assistentin „Kiana“, die schneller über Störungen und Verspätungen informieren soll. — [ZDFheute](https://www.zdfheute.de/panorama/bahn-information-ki-kunden-hilfe-100.html); [CIO](https://www.cio.de/article/4194310/deutsche-bahn-investiert-50-millionen-in-it-und-ki.html)
- In den Leitstellen soll KI eingehende Störungsinformationen schneller verarbeiten und an die Kundenkanäle weitergeben. Dass die Texte generativ entstehen, ist nicht belegt. — [news.at](https://www.news.at/ausflugsziele/deutsche-bahn-investiert-in-bessere-auskunfte); [t3n](https://t3n.de/news/gleiswechsel-verspaetung-wagenreihung-wie-die-bahn-mithilfe-von-ki-fuer-bessere-reiseinformationen-sorgen-will-1732476/)
- DB Regio nutzt SUMM AI, um Fahrgast- und Störungsinformationen in Leichte Sprache zu übersetzen. Das Tool läuft als Web-Anwendung im Browser. — [IHK München „Klare Worte dank KI“](https://www.ihk-muenchen.de/magazin/unternehmen/unternehmen-in-oberbayern/klare-worte-dank-ki.html)
- Die Regeln für Leichte Sprache sind in DIN SPEC 33429 standardisiert. — [Uni Würzburg](https://www.uni-wuerzburg.de/en/news-and-events/news/detail/news/klao-start-up/)

**Data-to-Text bei Fahrerfeedback und Fahrtberichten**
- Braun, Reiter und Siddharthan (ENLG 2015) erzeugten textuelles Fahrerfeedback aus Telematikdaten. Fahrer zogen den generierten Text den bisherigen Feedbackformen vor. — [ACL W15-4726](https://aclanthology.org/W15-4726/)
- SaferDrive (Natural Language Engineering 2018) erstellt wöchentliche NLG-Berichte per Smartphone-App und hatte messbar positiven Einfluss aufs Fahrverhalten, vor allem auf Geschwindigkeitsübertretungen. — [core.ac.uk](https://core.ac.uk/download/146487433.pdf)
- DrivingBeacon (NLG4Health 2022) erzeugt regelbasierte wöchentliche Data-to-Text-Berichte aus Handy-Sensoren. — [ACL 2022.nlg4health-1.1](https://aclanthology.org/2022.nlg4health-1.1)
- Folgearbeiten: ein kulturell angepasstes Fahrerfeedback für Nigeria (2025) und „One Feedback System Does Not Fit All“ (INLG 2026) zur Lokalisierung von Data-to-Text-Coaching. — [arXiv 2509.04478](https://arxiv.org/html/2509.04478v1); [INLG 2026](https://aclanthology.org/2026.inlg-long.60/)
- Strava „Athlete Intelligence“ erzeugt per generativer KI eine kurze Zusammenfassung unter jeder Aktivität, auch für Radfahrten. Es startete als Beta in 14 Sprachen. Kritiker nennen die Funktion „pointless“, und Titel-Witze wurden als echte Leistung fehlinterpretiert. — [Strava Support](https://support.strava.com/hc/en-us/articles/26786795557005-Athlete-Intelligence-on-Strava); [Cycling Weekly](https://www.cyclingweekly.com/news/strava-says-its-new-ai-feature-is-not-a-novelty-but-i-think-its-pointless)

**Fahrzeug und Fahrrad**
- VW integriert ChatGPT in den Sprachassistenten IDA. Anfragen, die das VW-System nicht beantworten kann, gehen anonymisiert in die Cloud, und ChatGPT hat keinen Zugriff auf Fahrzeugdaten. — [VW Newsroom](https://www.volkswagen-newsroom.com/de/pressemitteilungen/chatgpt-ist-ab-sofort-in-vielen-volkswagen-modellen-verfuegbar-18459)
- Bosch eBike Flow 1.36 (Juli 2026) bringt einen KI-Assistenten als Beta. Er beantwortet Fragen zu Funktionen und Komponenten aus Help Center und Bedienungsanleitungen, in der App und damit in der Cloud. Eine generative Fahrtzusammenfassung von Bosch fand ich nicht. — [Bosch eBike Flow 1.36](https://www.bosch-ebike.com/at/produkte/ebike-flow-app/updates/version-1-36); [iphone-ticker](https://www.iphone-ticker.de/bosch-erweitert-ebike-flow-app-individueller-boost-und-ki-assistent-280958/)

**Laden**
- Ladepunkte melden Fehler per OCPP-StatusNotification (`errorCode`, `vendorErrorCode`, `info`). Die US-Initiative ChargeX empfiehlt einen Satz „Minimum Required Error Codes“ (MREC), übertragen über `vendorErrorCode`. — [INL ChargeX MREC](https://inl.gov/chargex/mrec); [Flipturn-Blog](https://www.getflipturn.com/blog/understanding-ocpp-error-codes)
- Typisches Beispiel für einen nutzerseitigen Text bei Alfen: Fehler 001 heißt „Not able to charge. Please call for support.“ Das ist nichtssagend, und genau da setzt die Idee an. — [Alfen KB](https://aceservice.alfen.com/en-us/knowledgebase/article/KA-01293)

**Tour-Guide**
- GPS-ausgelöste Kommentarsysteme für Busse sind kommerziell verbreitet, etwa HearoGuide mit bis zu 32 Sprachen und VoiceMap für Busbetreiber. Beide spielen vorproduzierte Audios ab und erzeugen keinen Text. — [headsets.at](https://headsets.at/en/gps-audio-tour-systems/); [VoiceMap](https://voicemap.me/partner/bus_train_boat_tours)
- Die DB-Audioguides weisen per Push auf Sehenswürdigkeiten entlang der Strecke hin, berechnet aus dem Fahrplan statt per GPS. — [iphone-ticker](https://www.iphone-ticker.de/unterhaltsame-reisebegleiter-die-audioguides-der-deutschen-bahn-68365/)

**Stand der Technik bei Sprachmodellen auf Mikrocontrollern**
- Ports von llama2.c laufen auf dem ESP32-S3: das 260K-Modell TinyStories mit rund 19 bis 30 tok/s, stories15M int8 mit 1,49 tok/s und ein Modell mit 28,9 M Parametern mit 9,88 tok/s. Alle brauchen PSRAM im MB-Bereich und erzeugen englische Kindergeschichten. Fragen beantworten sie nicht. — [esp32-llm (DaveBben-Fork, jstephencorey)](https://github.com/jstephencorey/esp32-llm); [slvDev/esp32-ai](https://github.com/slvDev/esp32-ai); [The Register 08/2026](https://theregister.com/edge-and-iot/2026/08/04/dev-proves-llms-will-run-on-anything-even-a-10-microcontroller/5283088); [Hackster](https://www.hackster.io/news/microcontrollers-telling-micro-stories-0ff88720278c)

### Inferences
- (Einschätzung) Die Branche kennt generierten Kurztext gut, aber als Vorlagen-TTS oder Cloud-KI. Ein deutsches Modell, das offline auf einem ESP8266 ohne PSRAM Fragen zu Fakten beantwortet, unterscheidet sich klar von den ESP32-S3-Demos, die englische Geschichten erzählen.
- (Einschätzung) VDV 736 / SIRI-SX mit seinen Satzbausteinen ist der stärkste Anker in der Fachwelt. Jeder ÖPNV-Profi kennt die Strukturierung nach Ursache, Auswirkung und Empfehlung.

### Gaps
- Die konkreten Standardsätze der BS-KI-Ereignistexte, die ChargeX-MREC-Liste und die Details der INIT-Pressemitteilung waren gesperrt (tp-info.ch, mrec.evgo.com, initse.com). Für Beispielsätze müssen diese Hosts erlaubt werden.
- Wie Bordrechner von IVU und INIT Ansagen aus Textbausteinen zusammensetzen (VDV 453/454, Ansagelisten), ist öffentlich nicht beschrieben.
- Ob DB/Kiana Störungstexte generativ formuliert, ist nicht belegt. Die Quellen sprechen nur von Auswertung und Weiterleitung.
- Produkte, die OBD-Fehlercodes oder Warnleuchten offline in natürlichem Deutsch erklären, habe ich nicht recherchiert. VW IDA und ChatGPT haben laut VW keinen Zugriff auf Fahrzeugdaten.

## Kandidaten: 12 Use Cases mit Gerät, Input, Beispieltext, Chip-Argument, Prior Art und Wirkung

Alle Beispielsätze sind ausgedacht und zeigen nur das Zielformat. Die Bewertungen sind Einschätzungen.

1. **Haltestellenansage mit Umstiegen (GTFS → Ansage)**
   - Gerät/Setting: Bordrechner-Ersatz oder Display im Bus.
   - Input: GTFS-Fahrt plus nächster Halt.
   - Beispiel: „Nächster Halt: Rathaus. Umstieg zu den Linien 3 und 7 und zur S1. Ausstieg rechts.“
   - Warum Chip: Ansage ohne Bordrechner und ohne Netz, Nachrüstung für Kleinbusse und On-Demand-Shuttles.
   - Prior Art: TTS-Ansagesysteme ([Funkwerk](https://funkwerk.com/wp-content/uploads/2025/03/Fahrgastinformation-blick-auf-das-grosse-ganze.pdf)), [ZVV-Regeln](https://www.zvv.ch/content/dam/zvv/stako/fahrzeug/Ansagen%20und%20Durchsagen%20im%20Fahrzeug.pdf).
   - Wirkung (Einschätzung): Jeder ÖPNV-Profi erkennt das Format sofort. Der Text ist aber so stark templatisiert, dass Kritiker fragen werden, wozu man dafür ein Modell braucht.

2. **Störungstext nach VDV 736 aus Ursache und Auswirkung**
   - Gerät/Setting: Leitstelle-Gateway oder Anzeiger am Steig.
   - Input: Ursachencode, Linie, Abschnitt, Dauer.
   - Beispiel: „Wegen einer Weichenstörung fährt die S2 zwischen Ost und Messe nur alle 20 Minuten. Bitte nutzen Sie die U4.“
   - Warum Chip: Ein Anzeiger formuliert lokal aus Codes und braucht keine Redaktion.
   - Prior Art: [VDV 736/SIRI-SX](https://www.fahrplanentwurf.ch/sites/default/files/2023-11/siri-sx_vdv736_v580_ems-ski_v2.1_deu.pdf), [BS-KI Ereignistexte](https://tp-info.ch/sites/default/files/2025-01/BS-KI_Anhang1_Ereignistexte_V2.pdf), [DB Kiana](https://www.zdfheute.de/panorama/bahn-information-ki-kunden-hilfe-100.html), [INIT bei DB Regio Bus BW](https://www.initse.com/ende/news-resources/knowledge-database/press-releases/2025/automated-incident-management-and-passenger-information-system-for-db-regio-bus-baden-wuerttemberg/).
   - Wirkung (Einschätzung): Sehr hoch. Das Thema Störungskommunikation ist ein Dauerschmerz und durch die 50 Mio. € der DB gerade aktuell.

3. **Ladesäule erklärt einen abgebrochenen Ladevorgang**
   - Gerät/Setting: Controller im Ladepunkt.
   - Input: OCPP-`errorCode` oder `vendorErrorCode` plus Ladezustand.
   - Beispiel: „Ladevorgang beendet: Das Fahrzeug hat die Ladung abgelehnt. Bitte Stecker neu einstecken und erneut starten.“
   - Warum Chip: Der Controller ist ohnehin schon da und kann auch offline erklären, gerade bei Funkloch in der Tiefgarage.
   - Prior Art: [ChargeX MREC](https://inl.gov/chargex/mrec), [Alfen-Fehlertext](https://aceservice.alfen.com/en-us/knowledgebase/article/KA-01293).
   - Wirkung (Einschätzung): Hoch bei E-Mobilitätsleuten, weil frustrierende Ladeerlebnisse bekannt sind.

4. **E-Bike-Fahrtbericht (Data-to-Text)**
   - Gerät/Setting: Fahrradcomputer oder Motor-Controller.
   - Input: km, Höhenmeter, Akkuverbrauch, Unterstützungsstufe.
   - Beispiel: „Heute 23 km mit 310 Höhenmetern. Du hast 41 % Akku gebraucht, meist im Eco-Modus. Gute Tour!“
   - Warum Chip: läuft auf dem Gerät ohne App und ohne Cloud.
   - Prior Art: [Strava Athlete Intelligence](https://support.strava.com/hc/en-us/articles/26786795557005-Athlete-Intelligence-on-Strava), [SaferDrive](https://core.ac.uk/download/146487433.pdf), [Bosch Flow KI-Assistent](https://www.bosch-ebike.com/at/produkte/ebike-flow-app/updates/version-1-36).
   - Wirkung (Einschätzung): Mittel bis hoch. Das Thema ist sympathisch und nahbar.

5. **Fahrerfeedback, Eco- oder Sicherheitscoach im Flottenfahrzeug**
   - Gerät/Setting: Telematikbox.
   - Input: Ereignisse wie harte Bremsungen, Überschreitungen oder Leerlauf.
   - Beispiel: „Drei starke Bremsungen auf der B27. Mehr Abstand spart Sprit und Nerven.“
   - Warum Chip: Die Telematikboxen sind bereits verbaut, Feedback kommt sofort und ohne Backend.
   - Prior Art: [Braun et al. 2015](https://aclanthology.org/W15-4726/), [DrivingBeacon](https://aclanthology.org/2022.nlg4health-1.1), [INLG 2026](https://aclanthology.org/2026.inlg-long.60/).
   - Wirkung (Einschätzung): Hoch bei Flotten- und Versicherungsleuten. Die Forschung zeigt, dass solcher Text das Verhalten verbessert.

6. **Automatischer Fahrtenbucheintrag aus GPS**
   - Gerät/Setting: OBD- oder GPS-Logger.
   - Input: Start, Ziel, km, Uhrzeit, Fahrtzweck.
   - Beispiel: „09.12., 7:42–8:15 Uhr, Esslingen → Stuttgart Mitte, 18 km, dienstlich (Kundentermin).“
   - Warum Chip: Daten bleiben auf dem Gerät, was dem Datenschutz-Narrativ hilft.
   - Prior Art: Fahrtenbuch-Apps, hier nicht recherchiert (Gap).
   - Wirkung (Einschätzung): Niedrig. Der Text ist fast reine Tabelle, ein Modell bringt hier kaum Mehrwert.

7. **Ortsbezogener Reiseführer im Bus oder Zug**
   - Gerät/Setting: Box mit GPS und Display oder Lautsprecher.
   - Input: GPS-Position plus Faktentabelle zu Sehenswürdigkeiten (Wikipedia/Wikivoyage).
   - Beispiel: „Links sehen Sie die Burg Teck. Sie wurde im 12. Jahrhundert gebaut und ist 775 m hoch.“
   - Warum Chip: Funktioniert offline auch im Funkloch auf dem Land und passt perfekt zur Faktentabelle von UltraTiny.
   - Prior Art: [HearoGuide](https://headsets.at/en/gps-audio-tour-systems/), [VoiceMap](https://voicemap.me/partner/bus_train_boat_tours), [DB-Audioguides](https://www.iphone-ticker.de/unterhaltsame-reisebegleiter-die-audioguides-der-deutschen-bahn-68365/). Diese spielen vorproduziertes Audio ab und erzeugen keinen Text.
   - Wirkung (Einschätzung): Sehr hoch für Demo und Storytelling, mittel für die Relevanz im Kerngeschäft.

8. **Warnleuchte oder OBD-Code im Klartext**
   - Gerät/Setting: OBD-Dongle mit Mini-Display.
   - Input: DTC wie P0420 plus Kilometerstand.
   - Beispiel: „P0420: Katalysator arbeitet schwach. Weiterfahren möglich, bald Werkstatt besuchen.“
   - Warum Chip: offline, für wenige Euro, mit Klartext statt Code.
   - Prior Art: [VW IDA/ChatGPT](https://www.volkswagen-newsroom.com/de/pressemitteilungen/chatgpt-ist-ab-sofort-in-vielen-volkswagen-modellen-verfuegbar-18459), ohne Zugriff auf Fahrzeugdaten. Weitere Produkte habe ich nicht recherchiert.
   - Wirkung (Einschätzung): Mittel. Das Risiko liegt in Halluzinationen bei einem sicherheitsrelevanten Thema.

9. **Sprechende Haltestelle oder Info-Kiosk (Frage → Antwort)**
   - Gerät/Setting: Stele an der Haltestelle mit Taster.
   - Input: Frage über das Lexikon („Wann fährt der 42 zum Bahnhof?“) plus lokaler Fahrplan.
   - Beispiel: „Der Bus 42 zum Bahnhof fährt um 14:12 Uhr ab Steig B.“
   - Warum Chip: Bremerhaven zeigt, dass Kosten das Hemmnis sind, und genau die drückt ein Chip für wenige Euro.
   - Prior Art: [Bremerhaven TTS-Haltestellen](https://interregeurope.eu/good-practices/integrated-text-to-speech-module-loudspeaker-and-wireless-push-button-at-bus-stops-for-visititors), [OSM-Tag](https://wiki.openstreetmap.org/DE:Key:passenger_information_display:speech_output).
   - Wirkung (Einschätzung): Hoch. Das ist die direkte Fortsetzung des bestehenden Frage-Antwort-Demos.

10. **Leichte-Sprache-Fahrgastinfo**
    - Gerät/Setting: Anzeiger oder Kiosk.
    - Input: Störungs- oder Fahrtdaten.
    - Beispiel: „Der Zug kommt später. Er kommt in 15 Minuten. Bitte warten Sie hier.“
    - Warum Chip: kurze Sätze und kleines Vokabular, ideal für ein Modell mit 0,6 M Parametern.
    - Prior Art: [SUMM AI bei DB Regio](https://www.ihk-muenchen.de/magazin/unternehmen/unternehmen-in-oberbayern/klare-worte-dank-ki.html), [DIN SPEC 33429](https://www.uni-wuerzburg.de/en/news-and-events/news/detail/news/klao-start-up/).
    - Wirkung (Einschätzung): Hoch, wegen der Inklusion und weil das kleine Modell hier eine Stärke ausspielt.

11. **Sharing-Fahrzeug, Wartungs- oder Zustandsnotiz**
    - Gerät/Setting: IoT-Modul in Lastenrad oder Scooter.
    - Input: Sensorwerte wie Bremsbelag, Reifendruck oder Ladezyklen.
    - Beispiel: „Rad 17: Hinterreifen 1,8 bar, bitte aufpumpen. Akku hat 412 Zyklen.“
    - Warum Chip: Das Modul ist ohnehin verbaut.
    - Prior Art: Fleet-Management-Software, hier nicht recherchiert.
    - Wirkung (Einschätzung): Niedrig bis mittel, weil das Publikum klein ist.

12. **Paket- oder Logistik-Tracker mit Statusmeldung**
    - Gerät/Setting: Tracker-Tag.
    - Input: Ereignis plus Ort.
    - Beispiel: „Ihr Paket ist in Kornwestheim angekommen und wird morgen zugestellt.“
    - Warum Chip: kaum, denn Statusmeldungen entstehen im Backend.
    - Prior Art: Paketdienste.
    - Wirkung (Einschätzung): Niedrig. Das ist Logistik eher als Mobilität im engeren Sinn.

### Takeaway
Fachlich am stärksten sind 2 (Störungstext nach VDV 736), 3 (Ladesäule), 9 (Haltestellen-Kiosk mit Frage und Antwort), 7 (Reiseführer an der Strecke) und 5 oder 10 (Fahrercoach oder Leichte Sprache). Das ist eine Einschätzung.

### Cited Findings
- Siehe die Einzelbelege oben in den Kandidaten und im ersten Abschnitt.

### Inferences
- (Einschätzung) 6, 11 und 12 sind fast reine Vorlagen-Texte. Ein Modell bringt dort kaum sichtbaren Mehrwert gegenüber `printf`, und das wäre bei LinkedIn ein naheliegender Kritikpunkt.
- (Einschätzung) Bei 8 (OBD) stehen sicherheitsrelevante Erklärungen gegen eine Grammatik, die nur in 65 bis 100 % der Fälle stimmt. Das ist heikel und nur mit Faktentabelle plus Vorlage tragbar.

### Gaps
- Für 6, 11 und 12 habe ich keine Produkte als Prior Art recherchiert.

## Welche Ausgaben sind kurz (≤ 200 Zeichen) und repetitiv genug?

### Takeaway
Haltestellenansagen, Störungstexte nach VDV 736, Ladefehler, Leichte Sprache und Fahrercoach-Sätze sind typischerweise 60 bis 150 Zeichen lang. Sie kommen aus einem kleinen, geschlossenen Vokabular mit festem Satzbau (Ursache, Auswirkung, Empfehlung) und passen damit gut zu einem zeichenbasierten Modell mit 0,6 M Parametern. Bei 5 Zeichen/s dauert ein Satz mit 100 Zeichen rund 20 s. Das ist für Displays akzeptabel, für Live-Ansagen knapp.

### Cited Findings
- Die Standardsätze sind nach den VDV-736-Elementen gegliedert, die Texte sind also strukturiert und wiederkehrend. — [BS-KI Ereignistexte](https://tp-info.ch/sites/default/files/2025-01/BS-KI_Anhang1_Ereignistexte_V2.pdf) (nur Snippet)
- Haltestellenansagen sind normiert: jede Haltestelle wird angesagt, Zusatzinfos sind optional. — [ZVV](https://www.zvv.ch/content/dam/zvv/stako/fahrzeug/Ansagen%20und%20Durchsagen%20im%20Fahrzeug.pdf)
- Leichte Sprache ist nach DIN SPEC 33429 auf kurze Sätze ausgelegt. — [Uni Würzburg](https://www.uni-wuerzburg.de/en/news-and-events/news/detail/news/klao-start-up/)
- Vergleich mit anderen Projekten: ESP32-S3-Demos brauchen 1 MB+ PSRAM und liefern 1,5 bis 30 tok/s für englische Geschichten. — [esp32-llm](https://github.com/jstephencorey/esp32-llm); [slvDev/esp32-ai](https://github.com/slvDev/esp32-ai)

### Inferences
- (Einschätzung) Die Geschwindigkeit von 5 Zeichen/s passt zu einem Lauftext-Display oder zur Konsole. Eine Ansage in Echtzeit mit TTS bräuchte einen Puffer, also die Generierung vor Erreichen des Halts. Für Störungs-, Lade- und Kiosk-Texte ist die Latenz unkritisch.
- (Einschätzung) Freie Textteile wie beim Reiseführer sind riskanter, weil die Grammatik nur in 65 bis 100 % stimmt. Faktentabelle plus kurze Sätze halten das Risiko klein.

### Gaps
- Echte Längenverteilungen von SIRI-SX-Texten oder DB-Durchsagen habe ich nicht gefunden.

## Welche Demo wäre auf LinkedIn am eindrucksvollsten (aus Sicht eines Mobility-Profis)?

### Takeaway
Einschätzung: Am stärksten wäre der **Störungs-Anzeiger**. Eine kleine Platine mit Display bekommt einen VDV-736-artigen Code („Weichenstörung, S2, 20 min“) und schreibt live einen verständlichen deutschen Satz, offline und für unter 5 €. Er trifft den aktuellen Schmerzpunkt (DB Sofortprogramm 50 Mio. €, Kiana) und stellt „Cloud-KI für Millionen“ gegen „Chip für Euro“. Platz zwei ist der **Reiseführer an der Strecke**, weil er visuell und emotional am stärksten ist, Platz drei die **Ladesäule, die sich erklärt**.

### Cited Findings
- DB investiert 50 Mio. € in KI-Kundenkommunikation bei Störungen, als Aufhänger für einen Kontrast. — [CIO](https://www.cio.de/article/4194310/deutsche-bahn-investiert-50-millionen-in-it-und-ki.html)
- Das Interesse an Sprachmodellen auf Mikrocontrollern ist 2026 groß: The Register und TechRadar berichten über ESP32-Demos. — [The Register](https://theregister.com/edge-and-iot/2026/08/04/dev-proves-llms-will-run-on-anything-even-a-10-microcontroller/5283088); [TechRadar](https://www.techradar.com/au/pro/the-next-age-of-llms-dev-gets-a-small-llm-running-at-10-tokens-a-second-locally-on-a-usd10-microcontroller)
- Die Kosten von Haltestellen-Sprachmodulen sind dokumentiert ein Hemmnis. — [Interreg Bremerhaven](https://interregeurope.eu/good-practices/integrated-text-to-speech-module-loudspeaker-and-wireless-push-button-at-bus-stops-for-visititors)

### Inferences
- (Einschätzung) Vorschlag für fünf Ideen: (1) Störungs-Anzeiger nach VDV 736, (2) Ladesäule erklärt den Fehler, (3) sprechende Haltestelle mit Frage und Antwort, (4) Reiseführer an der Linie, (5) Fahrercoach oder Leichte-Sprache-Info.
- (Einschätzung) Für die Glaubwürdigkeit zählt, dass der Text aus Fakten entsteht und nicht frei halluziniert. Gegenüber der Fachwelt sollte das als Schutzschicht betont werden.
- (Einschätzung) Gutes Diskussionspotenzial auf LinkedIn: „Brauchen Anzeiger Cloud-KI, oder reicht ein Chip?“

### Gaps
- Daten zur Resonanz vergleichbarer Mobility-Posts habe ich nicht gefunden.
