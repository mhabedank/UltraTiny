# Risiken, Gegenargumente und Fallstricke: Offline-Faktengerät für Mobilität (ESP8266) und was bei Fachpublikum ankommt

Stand der Recherche: 2026-12-08. Hinweis: gesetze-im-internet.de war aus der Session nicht erreichbar (Netzwerk-Allowlist). Gesetzestexte wurden daher über Sekundärquellen (ADAC, LTO, BMV, test.de, Bundestag) belegt, nicht über den Primärtext.

## Data volatility: Wie oft ändern sich deutsche Mobilitätsfakten?

### Takeaway
Fast alle naheliegenden "Mobilitätsfakten" für Laien (Bußgelder, Ticketpreise, Führerscheinregeln, Fahrpläne) ändern sich im Abstand von Monaten bis wenigen Jahren, teils rückwirkend chaotisch (Formfehler 2020). Eine zur Build-Zeit eingefrorene Faktentabelle veraltet bei Preisen jährlich, bei Fahrplänen innerhalb von Wochen.

### Cited Findings
**Bußgeldkatalog / StVO**
- StVO-Novelle mit höheren Bußgeldern galt ab 28. April 2020, wurde Anfang Juli 2020 wegen eines Formfehlers (Verstoß gegen Zitiergebot laut ADAC-Juristen) teilweise wieder außer Kraft gesetzt; ein Kompromiss scheiterte im November 2020 — [auto motor und sport](https://www.auto-motor-und-sport.de/verkehr/stvo-novelle-mit-formfehler-schaerfere-fahrverbote-ungueltig/); [test.de](https://www.test.de/Neuer-Bussgeldkatalog-So-viel-kosten-Verkehrsverstoesse-jetzt-5592214-0/)
- Neuer Bußgeldkatalog: Bundesrat 8. Oktober 2021, Verkündung BGBl. I S. 4688 am 19. Oktober 2021, in Kraft 9. November 2021; für Verstöße davor gelten die alten Sätze — [bussgeldkatalog.org (alt)](https://www.bussgeldkatalog.org/alt/); [BMV](https://www.bmv.de/SharedDocs/DE/Artikel/StV/Strassenverkehr/update-stvo-novelle.html?editorSupport=true)
- Folge für ein Faktengerät: Zwischen April 2020 und November 2021 galten je nach Tatzeitpunkt unterschiedliche Beträge; ein Gerät von Mitte 2020 hätte falsche Werte gezeigt — abgeleitet aus [bussgeldkatalog.org (alt)](https://www.bussgeldkatalog.org/alt/)
- Neues StVG am 14. Juni 2024 verabschiedet, StVO-Novelle am 5. Juli 2024 vom Bundesrat beschlossen, in Kraft 11. Oktober 2024 (Schwerpunkt: Spielräume für Kommunen, Umwelt/Klima/Gesundheit als Belange) — [Bundesregierung](https://www.bundesregierung.de/breg-de/aktuelles/stvo-novelle-2023-2229430); [Agora Verkehrswende Übersicht](https://agora-verkehrswende.de/fileadmin/Projekte/2024/UEbersicht_Strassenverkehrsrechtsreform/Agora-Verkehrswende_Reform_Strassenverkehrsrecht_Uebersicht.pdf)
- Seit 22. August 2024 gilt ein gesetzlicher THC-Grenzwert von 3,5 ng/ml (vorher richterrechtlich 1 ng/ml), neuer § 24a Abs. 1a StVG, Alkoholverbot für Cannabiskonsumenten (Abs. 2a), Cannabisverbot für Fahranfänger — [LTO](https://www.lto.de/recht/nachrichten/n/bundesrat-zustimmung-aenderung-stvg-konsum-cannabis-autofahren-thc-grenzwert); [BMV](https://www.bmv.de/SharedDocs/DE/Artikel/K/sechstes-gesetz-zur-aenderung-des-strassenverkehrsgesetzes-verkuendet.html)

**Führerschein (FeV / EU)**
- EU-Führerscheinrichtlinie (EU) 2025/2205, Parlament 21. Oktober 2025, veröffentlicht 5. November 2025, ersetzt 2006/126/EG; 3 Jahre Umsetzungsfrist plus 1 Jahr Anwendung, schrittweise bis ca. 2030 (digitaler Führerschein, begleitetes Fahren ab 17, grenzüberschreitende Fahrverbote) — [WKO](https://www.wko.at/transport-verkehr/fahrschulen-allgemeiner-verkehr/neue-eu-fuehrerschein-richtlinie-veroeffentlicht); [EUR-Lex Verfahren 2023/0053/COD](https://eur-lex.europa.eu/procedure/DE/2023_53); [ADAC Führerschein 2026](https://www.adac.de/verkehr/rund-um-den-fuehrerschein/fuehrerscheinaenderungen-2024/)
- Deutsche Umsetzung: Stand der FeV-Anpassung im Dezember 2026 nicht verifiziert; Sekundärquellen schätzten 2025 noch "drei bis vier Jahre" — [ergo.de](https://www.ergo.de/de/rechtsportal/verkehrsrecht/fuehrerschein-und-fahrerlaubnis/was-aendert-sich-rund-um-den-fuehrerschein) (Ratgeber, mittlere Verlässlichkeit)

**Deutschlandticket**
- Preisverlauf: 49 € (Mai 2023) → 58 € (2025) → 63 € (1.1.2026) → 66,80 € ab 1.1.2027; seit September 2026 Preisindex statt Verhandlung — [ZDFheute 2027](https://www.zdfheute.de/politik/deutschland/deutschlandticket-preis-2027-regionalverkehr-nahverkehr-100.html); [ZDFheute 2026](https://www.zdfheute.de/politik/deutschlandticket-dticket-verkehr-nahverkehr-preis-erhoehung-100.html); [Bayer. StMB](https://www.stmb.bayern.de/med/pressemitteilungen/pressearchiv/2026/115/index.php)
- Ein Gerät, das im Dezember 2026 gebaut wird, ist damit für diesen Fakt nach drei Wochen veraltet. Mit Preisindex ist künftig jährliche Änderung praktisch sicher — abgeleitet aus derselben Quelle.

**Fahrpläne**
- Bundesweiter DELFI-GTFS-Datensatz: Transitland zeigt eine Version vom 2026-11-07 mit Gültigkeit 24.10.–12.12.2026, also nur ca. 7 Wochen Gültigkeitsfenster — [Transitland f-delfi~de](https://www.transit.land/feeds/f-delfi~de)
- BayernInfo nennt für DELFI-Sollfahrplandaten wöchentlichen Aktualisierungszyklus; Echtzeit separat via VDV 453 mit Vertrag — [BayernInfo](https://www.bayerninfo.de/en/about-bayerninfo-1/data-offer/public-transport-data)
- KVV aktualisiert seinen GTFS-Export "nahezu täglich" — [MobiData BW KVV](https://mobidata-bw.de/nl/dataset/kvv-fahrplandaten/resource/1fda1bc7-87ac-4695-b366-ca56845a2d26)

### Inferences
- Volatilitätsklassen (Schätzung aus obigen Belegen): Fahrplan = Tage/Wochen; Ticketpreise = jährlich; Bußgeldbeträge = alle paar Jahre, aber mit Sprüngen und Rechtsunsicherheit; Führerscheinregeln = mehrjährige Übergänge mit Zwischenständen. Am stabilsten sind Definitionen und Strukturfakten (z. B. Verkehrszeichen-Bedeutung, Fahrerlaubnisklassen-Systematik, physikalische/technische Größen, historische Fakten wie Einführungsdatum D-Ticket Mai 2023) — diese sind aber weniger "nützlich".
- Für eine Demo ist ein Fakt mit Datumsstempel ("Stand: Build 2026-12") Pflicht; jede Antwort ohne Gültigkeitsdatum ist irreführend.
- Historische/abgeschlossene Fakten (z. B. "Wann trat der Bußgeldkatalog 2021 in Kraft?") veralten nicht — ein Pivot von "aktueller Wert" zu "Chronik/Regelgeschichte" entschärft das Volatilitätsproblem.

### Gaps
- Keine Belege zu EV-Modelldaten (Reichweite/Ladeleistung per OTA-Update geändert) und Ladetarif-Änderungsfrequenz gesucht/gefunden; anzunehmen hochvolatil, aber unbelegt.
- Ob nach 2024 weitere Bußgeldkatalog-Änderungen (2025/2026) erfolgt sind, nicht verifiziert.
- Primärtexte (gesetze-im-internet.de) nicht erreichbar.

## Liability/safety: veraltete oder falsche Rechtsauskünfte, Ablenkungsverbot, Disclaimer

### Takeaway
Ein Gerät, das im Fahrzeug bedient wird, fällt unter § 23 Abs. 1a StVO (Gerichte zählen selbst Navi-Fernbedienungen dazu). Ab 9. Dezember 2026 gilt in der EU ein neues Produkthaftungsrecht, das Software ausdrücklich erfasst; nicht-kommerzielles Open Source ist ausgenommen, wer es in ein Produkt integriert, aber nicht.

### Cited Findings
- Handyverstoß: 100 € + 1 Punkt; mit Gefährdung 150 € + 2 Punkte + 1 Monat Fahrverbot; mit Sachbeschädigung 200 € + 2 Punkte + 1 Monat; Radfahrer 55 € — [ADAC](https://www.adac.de/verkehr/recht/verkehrsvorschriften-deutschland/handyverstoss/)
- Nur kurzer Blick erlaubt, Halten unzulässig — [ADAC](https://www.adac.de/verkehr/verkehrsvorschriften-verkehrssicherheit/ablenkung-auto/)
- OLG Hamm: auch Nutzung des Handys als Navi fällt unter das Verbot — [LTO](https://www.lto.de/recht/nachrichten/n/olg-hamm-beschluss-iii5rbs1113-autofahren-handy-mobiltelefon-navigationsgeraet)
- OLG Köln: Navi-Fernbedienung am Steuer verboten (100 €) — [Deutsche Handwerks Zeitung](https://www.deutsche-handwerks-zeitung.de/bussgeld-fernbedienung-fuer-navi-ist-am-steuer-verboten/150/32549/399382)
- Navi-App in Halterung darf nicht per Touch bedient werden — [test.de](https://www.test.de/Handy-am-Steuer-Das-sind-die-Regeln-Strafen-und-Urteile-5238589-0/)
- Neue Produkthaftungsrichtlinie (EU) 2024/2853: Umsetzung bis 9. Dezember 2026; deutscher Entwurf (BR-Drs. 775/25, BT-Drs. 21/4297) gilt für ab diesem Tag in Verkehr gebrachte Produkte; Software erfasst — [IHK Lippe-Detmold](https://www.ihk.de/lippe-detmold/hauptnavigation/beraten-und-informieren/innovation-und-digitalisierung/aktuelles2/neue-produkthaftungsrichtlinie-6358044); [BT-Drs. 21/4297](https://dserver.bundestag.de/btd/21/042/2104297.pdf)
- Ausnahme: freie und Open-Source-Software, die außerhalb einer Geschäftstätigkeit entwickelt/bereitgestellt wird; wer OSS in ein Produkt integriert, haftet — [PwC Legal](https://legal.pwc.de/de/news/fachbeitraege/einfuehrung-der-produkthaftung-fuer-software); [IHK Köln](https://www.ihk.de/koeln/hauptnavigation/recht-steuern/neues-produkthaftungsrecht-ab-dezember-2026-7219976)
- Abgrenzung "außerhalb einer Geschäftstätigkeit" vs. "nicht kommerziell" in Kommentaren uneinheitlich — [CMS](https://cms.law/de/deu/publication/2026-themen-die-sie-bewegen-werden/erweiterte-produkthaftung-ab-ende-2026)

### Inferences
- Ein im Auto bedienbares Faktengerät (Tasten, Display) wäre während der Fahrt rechtlich heikel; Sprachbedienung wäre nötig, die auf ESP8266 nicht realistisch ist. Sicherer Rahmen: Gerät explizit als "nicht während der Fahrt" / Beifahrer / Schulungs- oder Messe-Exponat positionieren.
- Ein Mobilitätsprofi, der beruflich auftritt, bewegt sich näher an "Geschäftstätigkeit" als ein reines Hobbyprojekt; solange nichts verkauft wird, ist das Produkthaftungsrisiko gering, aber eine Weitergabe von Geräten (z. B. als Giveaway) würde die Frage neu stellen. Keine Rechtsberatung — Einschätzung.
- Rechtsauskünfte (Bußgeld, Promille, THC) sind die Fakten mit größtem Schadenspotenzial bei Veraltung; dort wären Disclaimer plus Stand-Datum minimal nötig, besser: diese Kategorie meiden.

### Gaps
- Keine Belege zu Disclaimern konkreter Bußgeldrechner/Apps gesammelt (z. B. bussgeldkatalog.org-Haftungsausschluss).
- Verfahrensstand des deutschen ProdHaftG im Dezember 2026 (verabschiedet ja/nein) nicht bestätigt.
- § 23 Abs. 1a StVO Wortlaut nicht aus Primärquelle zitiert (Seite nicht erreichbar).

## Ist "Fact Lookup" in Mobilität überhaupt interessant vs. Live-Daten?

### Takeaway
Die Evidenz zeigt: Fahrgäste wollen vor allem Informationen zum aktuellen Betrieb, besonders bei Störungen. Das ist genau das, was ein Offline-Gerät nicht liefern kann. Statische Fakten sind für Fahrgäste sekundär.

### Cited Findings
- TU-Darmstadt-Befragung Regionalverkehr: Fahrgäste wollen Informationen zum Zugbetrieb; Wetter, News, Werbung sind zweitrangig; ca. 60 % wünschen mehr Information bei Fahrtunterbrechungen — [TU Darmstadt](https://www.tu-darmstadt.de/universitaet/aktuelles_meldungen/news_archive/news_details_en_272512.en.jsp)
- Echtzeitinformation reduziert Unsicherheit, erhöht Sicherheitsgefühl und Zufriedenheit; Information ist aber oft ungenau — [Frontiers in Psychology 2021 (PMC)](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8242956/)
- Unzureichende Information bei Schienenersatzverkehr führt zu Desorientierung und geringerer Akzeptanz — [Uni Wuppertal Kurzfassung 2026](https://oevm.uni-wuppertal.de/fileadmin/bauing/oevts/Kurzfassungen/2026/KF_2026-01_Arik.pdf)
- RMV: Apps zeigen andere Verspätungen als Anzeigen am Bahnsteig (Konsistenzproblem) — [RMV Roadmap Fahrgastinformation](https://www.rmv.de/c/fileadmin/documents/PDFs/_RMV_DE/Infomaterial/RMVintern/Roadmap-Fahrgastinformation.pdf)
- Pünktlichkeit ist eines der wichtigsten Qualitätsmerkmale für Fahrgäste (Schweiz) — [BAV QMS-Bericht 2024](https://www.bav.admin.ch/dam/de/sd-web/GvV8NWgRaEq5/qms_rpv_bericht_bav_2024.pdf)
- Auch im Auto: lokale Sprachmodelle sind 10–20 % ungenauer im Sprachverstehen, funktionieren dafür offline; OEMs (Audi, VW) nutzen hybride lokal/Cloud-Architektur, BMW koppelt Fahrzeugdatenbank an Cloud-LLM — [Computerwoche](https://www.computerwoche.de/article/2768659/hinter-den-kulissen-von-knight-rider.html); [Audi](https://www.audi.com/de/artikel/vom-prototyp-zur-seriewie-audi-conversational-ai-ins-fahrzeug-bringt-18382); [winfuture VW](https://winfuture.de/news,143596.html); [t3n BMW](https://t3n.de/news/bmw-amazon-ki-sprachassistent-auto-ces2024-1600695/)

### Inferences
- Das Gegenargument "Wozu offline Fakten nachschlagen, wenn jedes Smartphone online alles weiß?" ist stark. Der Wert eines Offline-Faktengeräts liegt nicht im Nutzwert für Fahrgäste, sondern in der Demonstration (Ressourcengrenzen, Nachvollziehbarkeit, keine Halluzination, Datenstand sichtbar).
- Nischen, wo offline plausibel ist: Funklöcher (Tunnel, ländlicher Raum), Fahrzeug-/Betriebshandbücher, Schulung (Fahrschule, Prüfungsfragen-Systematik), Museums-/Messeexponat. Keine davon in dieser Recherche mit Nachfragedaten belegt.
- OEM-Praxis "einfache Befehle lokal, Rest Cloud" stützt ein Narrativ "die Grundschicht muss offline funktionieren" — aber dort geht es um Fahrzeugfunktionen, nicht um Faktenwissen.

### Gaps
- Keine deutsche Studie gefunden, die Informationsbedürfnisse von Fahrgästen sauber rankt (DLR Viergutz/Brinkmann 2018 nur fragmentarisch: [DLR elib](https://elib.dlr.de/118411/1/Viergutz_Brinkmann_2018_DFI_DRT.pdf)).
- Keine VDV-Kundenbarometer-Zahlen erhoben.
- Keine Daten zur Mobilfunkabdeckung entlang von Bahnstrecken (Funkloch-Argument unbelegt).

## Sensor/Fahrzeugdaten (CAN, OBD-II, GPS auf ESP8266)

### Takeaway
Fahrzeugdaten wären ein anderes Projekt: Hardware (Transceiver, Controller), Fahrzeugzugang hinter Security-Gateways, Sicherheitsrisiken am Bus und Echtzeitdaten statt eingefrorener Fakten. Die ESP32-Familie hat einen CAN-Controller (TWAI), der ESP8266 nicht.

### Cited Findings
- ESP32 TWAI-Controller benötigt externen Transceiver (z. B. TJA105x, ISO 11898-2); CAN-FD-Frames werden nicht unterstützt und als Fehler interpretiert — [Espressif ESP-IDF TWAI](https://docs.espressif.com/projects/esp-idf/en/latest/api-reference/peripherals/twai.html)
- ESP32-S3 unterstützt kein Classic Bluetooth, was ELM327-Emulation erschwert; Projekt berichtet Treiber-Hänger im TWAI-Task — [EQM_OBDWEB (GitHub)](https://github.com/EQMOD/EQM_OBDWEB)
- Wer nur Werte lesen will, ist mit einem Standard-ELM327-Leser einfacher bedient — [CNX Software RejsaCAN](https://www.cnx-software.com/2023/05/12/rejsacan-esp32-s3-can-bus-board-arduino-car-hacking/)
- Security-Gateways filtern zwischen OBD-Port und Steuergeräten; FCA/Stellantis war Vorreiter, andere folgten — [Klavkarr](https://www.klavkarr.com/blog/56-understanding-secure-gateway)
- Dongles machen aus einer physischen eine entfernte Angriffsfläche; viele ELM327-Bluetooth-Dongles ohne oder mit fester PIN 1234/0000 — [USENIX Security 2020 (Wen et al.)](https://usenix.org/system/files/sec20-wen.pdf); [Pen Test Partners](https://www.pentestpartners.com/security-blog/obdeleven-vulnerability)
- Delegierte Verordnung (EU) 2026/699 regelt Secure Gateways, OBD-Zugang und RMI für unabhängige Marktteilnehmer (Sekundärzusammenfassung) — [Noerr](https://www.noerr.com/en/insights/delegated-regulation-eu-2026-699-sets-out-new-guidelines-for-secure-gateways-obd-access-and-rmi)

### Inferences
- ESP8266 hat (nach allgemeinem Wissen, hier nicht belegt) keinen CAN-Controller und kein Bluetooth; CAN bräuchte MCP2515 per SPI, was RAM/Pins weiter belastet. GPS (UART-NMEA) wäre technisch einfach, macht aber aus einem QA-System ein Telemetrie-/Logger-Projekt.
- Konzeptbruch: UltraTiny beantwortet Fragen aus einer kompilierten Faktentabelle; Sensordaten sind zeitvariant und brauchen Signalverarbeitung/Schwellwerte, keine Relationstabelle. Ein Hybrid ("Was bedeutet Fehlercode P0420?" als statische Tabelle) wäre die einzige Brücke ohne Fahrzeuganschluss — DTC-Bedeutungen sind relativ stabil (unbelegt).
- Eingriff in den Fahrzeug-CAN birgt Sicherheits- und Gewährleistungsrisiken; für eine öffentliche LinkedIn-Demo eines Mobilitätsprofis reputationsrelevant.

### Gaps
- Keine ESP8266-spezifische OBD/CAN-Quelle gefunden; Aussage zu fehlendem CAN-Controller nicht mit Espressif-Datenblatt belegt.
- UNECE R155-Anforderungen an OBD nicht im Primärtext geprüft.

## Was bei Fachpublikum (LinkedIn, Fachpresse) zu Edge-/Tiny-AI-Mobilität ankommt

### Takeaway
Belastbare Evidenz gibt es nur allgemein für B2B: Entscheider vertrauen substanzieller Thought Leadership mehr als Marketing, finden aber das meiste mittelmäßig. Bei Formaten führen Dokumente/Karussells beim Engagement. Zu "Demo vs. Benchmark-Bericht" im Edge-AI-Bereich wurde keine Evidenz gefunden.

### Cited Findings
- 2024 Edelman-LinkedIn B2B Thought Leadership Report (ca. 3.500 Entscheider, 7 Märkte): 73 % halten Thought Leadership für vertrauenswürdiger zur Beurteilung von Fähigkeiten als Marketingmaterial; nur 13 % bewerten die Qualität des Gelesenen als sehr gut/exzellent, 30 % als mittelmäßig — [Edelman 2024 Report (PDF)](https://www.edelman.com/sites/g/files/aatuss191/files/2024-02/_2024%20Edelman-LinkedIn%20B2B%20Thought%20Leadership%20Impact%20Report%20Final.pdf); [Edelman Übersicht](https://www.edelman.com/expertise/business-marketing/2024-b2b-thought-leadership-report)
- Socialinsider (2,45 Mio. Posts, 26.000 Company Pages, Daten 2025): native Dokumente 7,00 % Engagement-Rate (+14 % YoY), Video ca. 6 %; Multi-Image bekommt die meisten Likes — [Socialinsider LinkedIn Benchmarks](https://www.socialinsider.io/blog/linkedin-study/); [Social Media Today](https://www.socialmediatoday.com/news/report-shows-document-posts-on-linkedin-see-more-engagement/816551/)
- Metricool (577.180 Posts, 47.735 Seiten): Video +53 % Posts, +87 % Engagement im Jahresvergleich; Posts mit externen Links schnitten besser ab — widerspricht teils Socialinsider und LinkedIns eigener Darstellung; unterschiedliche Engagement-Definitionen — [Social Media Today (Metricool)](https://www.socialmediatoday.com/press-release/20250402-metricools-2025-linkedin-study-reveals-content-shifts-video-dominates-po); [Search Engine Journal](https://www.searchenginejournal.com/linkedin-study-finds-adding-links-boosts-engagement-by-13/544524/)
- Beide Studien basieren auf Company Pages, nicht persönlichen Profilen — [Socialinsider](https://www.socialinsider.io/blog/linkedin-study/)

### Inferences
- Für einen Mobilitätsprofi ist die Qualitätslücke (nur 13 % "sehr gut") die Chance: messbare, ehrliche Ergebnisse (RAM, Flash, Antwortzeit, Trefferquote, explizite Grenzen inkl. "warum kein Live-Fahrplan") heben sich ab. Eine sichtbare Auseinandersetzung mit den Risiken dieser Notiz (Veraltung, Haftung) ist selbst glaubwürdiger Inhalt.
- Format-Evidenz spricht für Dokument/Karussell (z. B. Messwerte + Grenzen) gegenüber reinem Text; Video wächst. Kein Beleg, dass "Demo" besser als "Benchmark-Bericht" funktioniert — beide lassen sich als Karussell kombinieren.

### Gaps
- Keine Evidenz zu Edge-AI-/TinyML- oder Mobilitäts-spezifischer Resonanz auf LinkedIn oder in Fachpresse (heise/golem/Automobilwoche) gefunden.
- Keine Daten zu persönlichen Profilen (statt Company Pages) oder deutschsprachigem Publikum.
- Kein heise-/golem-Artikel zu vollständig lokalen In-Car-Assistenten gefunden.
