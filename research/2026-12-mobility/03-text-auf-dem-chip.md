<!-- Deep-Research-Lauf vom 9. Dezember 2026 (dritte Runde: Kern bleibt ein Sprachmodell, das lesbaren deutschen Text auf dem Chip schreibt; fünf Mobility-Ideen). Drei Recherche-Agenten (Anwendungsfälle, Textkorpora, Tiny-LLM-Text), ein Bericht-Agent; Notizen unter notes/text/. Nicht gegengeprüft. -->

# Der Chip schreibt die Störungsmeldung selbst

Fünf Mobility-Fälle eignen sich für einen Proof of Concept, bei dem ein Modell mit 0,6M Parametern auf dem ESP8266 lesbaren deutschen Text schreibt. **Erstens der Störungs-Anzeiger:** Er macht aus einem Datensatz nach VDV 736 (Ursache, Auswirkung, Empfehlung) einen Fahrgastsatz, auf Wunsch auch in Leichter Sprache. **Zweitens die Ladesäule, die ihren Abbruch erklärt.** **Drittens eine Auskunft-Stele** („Wer darf was womit?“), die Fragen in ganzen Sätzen beantwortet. **Viertens ein Reiseführer an der Strecke.** **Fünftens ein Fahrtbericht oder Fahrercoach** nach der Fahrt. Alle fünf haben dieselbe Form: kurze Sätze von 60 bis 150 Zeichen, eine kleine Wortwelt und feste Satzmuster. Genau diese Form kann ein so kleines Modell lernen. Der Trick ist die Arbeitsteilung. Die Faktentabelle liefert jede Zahl und jeden Namen, das Modell schreibt nur den Satz drumherum, und eine Prüfung vergleicht vor der Anzeige jeden Wert mit dem Datensatz. Für LinkedIn trägt der Kontrast: Die öffentlichen Demos von Sprachmodellen auf Mikrocontrollern laufen auf einem ESP32-S3 mit Megabytes an Speicher und schreiben englische Kindergeschichten. Hier schreibt ein Chip mit rund 35 KB RAM deutsche Fachsätze aus echten Daten. Mein Favorit ist der Störungs-Anzeiger, knapp dahinter die Ladesäule. Die Wahl liegt beim Projektinhaber.

**Zum Lesen.** Jeder Abschnitt trennt **Belegt** (mit Quelle) und **Einschätzung** (mein Urteil oder eigene Rechnung, ohne Quelle). Alle Beispielsätze sind ausgedacht. Sie zeigen Länge und Stil, die ein Modell dieser Größe schaffen kann. Zahlen und Namen in den Beispielen sind Platzhalterwerte, keine geprüften Fakten. Die Eckdaten des Projekts (0,6M Parameter, int8, ca. 5 Zeichen/s, Kontext 104 Zeichen, ca. 35 KB RAM) stammen vom Projekt und wurden hier nicht neu gemessen.

**Grenzen der Quellen.** Folgende Hosts waren in der Recherche gesperrt: arxiv.org (auch ar5iv), huggingface.co, hackaday.com, cnx-software.com, theregister.com, creativecommons.org, tp-info.ch (Schweizer Ereignistexte), mrec.evgo.com (ChargeX-Fehlercodes) und initse.com (INIT). Angaben von dort stammen nur aus Such-Auszügen, nicht aus dem Volltext. Das betrifft vor allem TinyStories, die Decoding-Studien, die Presse zu slvDev und die konkreten Standardsätze der Schweizer Branche. Reichweiten von LinkedIn-Posts oder YouTube-Videos ließen sich nicht prüfen. Vor einer Veröffentlichung sollten die Zahlen am Original geprüft werden. Lizenzen sind nur notiert, nicht juristisch bewertet.

## Warum nur kurze Sätze aus Datensätzen funktionieren

**Belegt.** Kleine Modelle lernen Grammatik zuerst. In der TinyStories-Arbeit schreiben Modelle unter 10M Parametern flüssige Kurzgeschichten mit fast fehlerfreier Grammatik, wenn das Training nur einfache Wörter enthält. Allgemein trainierte Modelle mit 125M Parametern schaffen dagegen „selten mehr als ein paar Wörter“ zusammenhängend ([arXiv 2305.07759](https://arxiv.org/abs/2305.07759)). Grammatik entsteht früh, inhaltliche Konsistenz erst, als die Breite von 64 auf 128 wächst ([ar5iv 2305.07759](https://ar5iv.labs.arxiv.org/html/2305.07759), nur Such-Auszug). In der Data-to-Text-Forschung sind Auslassen und Erfinden die Hauptfehler, und selbst große Modelle kopieren Werte nicht zuverlässig ([SPOR, arXiv 2405.10650](https://arxiv.org/pdf/2405.10650)). Kurze, formelhafte Texte aus einem Datensatz gelingen dagegen gut. Wettervorhersagen von SumTime wurden von Nutzern sogar menschlichen Texten vorgezogen, auch wegen der Wortwahl ([IJCAI 2005](https://ijcai.org/proceedings/2005/297); [Reiter et al.](https://preview.aclanthology.org/fix_video/W05-1615.pdf)). Lange Zusammenfassungen vieler Datensätze im RotoWire-Stil scheitern auch bei großen Modellen ([Wiseman et al., EMNLP 2017](https://aclanthology.org/D17-1239/)).

**Einschätzung.** Die Breite 128 des Projekts liegt genau an der Schwelle, ab der TinyStories Konsistenz sah. Grammatik ist also realistisch, Zusammenhang über mehrere Sätze nur knapp. 104 Zeichen Kontext sind etwa 15 deutsche Wörter. Ein Text sollte deshalb aus ein bis zwei Sätzen bestehen. Bei 5 Zeichen/s dauert ein Satz mit 100 Zeichen rund 20 Sekunden. Werte aus Platzhaltern erscheinen sofort, weil sie nicht erzeugt werden. Ein Satz mit 120 Zeichen, davon 30 aus Platzhaltern, braucht also etwa 18 Sekunden. Das passt zu einem Anzeiger, der Text tippt, und zu einem Video. Für Dialog oder Live-Ansagen ohne Vorlauf ist es zu langsam.

**Alle fünf Ideen nutzen dieselbe Kette (Einschätzung):** Datensatz oder Frage → Lexikon und Faktentabelle (gibt es schon) → das Modell schreibt den Satz mit Platzhaltern → die Firmware füllt die Werte ein → die Faktenprüfung vergleicht → Anzeige, sonst Vorlage. Der Unterschied liegt nur im Datensatz und in der Textsorte.

## Fünf Ideen, jede mit eigener Textsorte

### Idee 1 – Störungs-Anzeiger: aus dem Störungscode wird ein Fahrgastsatz

**Szene und Gerät.** Ein kleiner Anzeiger am Bahnsteig, im Bus oder auf dem Schreibtisch für die Demo. ESP8266 mit OLED- oder E-Paper-Display. Der Satz baut sich Zeichen für Zeichen auf.

**Eingabe → Ausgabe.** Eingabe ist ein Datensatz in der Struktur von VDV 736: Ursache = Weichenstörung, Linie = S2, Abschnitt = Ostbahnhof–Messe, Auswirkung = 20-Minuten-Takt, Empfehlung = U4. Ausgabe:
„Wegen einer Weichenstörung fährt die S2 zwischen Ostbahnhof und Messe nur alle 20 Minuten. Bitte nutzen Sie die U4.“
„Die U4 fällt zwischen Rathaus und Zoo aus. Grund ist ein Notarzteinsatz. Ersatzbusse fahren ab Steig C.“
Variante Leichte Sprache, gleicher Datensatz: „Die S2 hat eine Störung. Sie fährt nur alle 20 Minuten. Bitte nehmen Sie die U4.“

**Modell vs. Tabelle.** Das Modell schreibt Satzbau, Verben und Verbindungen („wegen“, „nur alle“, „Bitte nutzen Sie“, „Grund ist“) und wählt die Reihenfolge. Aus Platzhaltern kommen Linie, Haltestellen, Minuten, Uhrzeiten und Steig. Die Ursache stammt aus einer geschlossenen Liste. Das Modell darf sie als Wort schreiben, die Prüfung vergleicht sie aber mit dem Code.

**Quellen und Lizenz.** **Belegt:** VDV 736 ist die deutsche Ausprägung der europäischen Schnittstelle SIRI-SX ([Schweizer Realisierungsdokument](https://www.fahrplanentwurf.ch/sites/default/files/2023-11/siri-sx_vdv736_v580_ems-ski_v2.1_deu.pdf); [GitHub blic-mw/UMS](https://github.com/blic-mw/UMS)). Die Schweizer Branche veröffentlicht einen Anhang „Ereignistexte“ mit Standardsätzen, gegliedert nach Ursache, Auswirkung und Empfehlung, aktuell Version 2 von Januar 2025 ([BS-KI Anhang 1](https://tp-info.ch/sites/default/files/2025-01/BS-KI_Anhang1_Ereignistexte_V2.pdf), gesperrt, nur Such-Auszug, Lizenz unbekannt). Linien- und Haltestellennamen liefert der bundesweite DELFI-GTFS-Feed unter **CC BY 4.0** mit Vermerk „Data source: DELFI e.V.“ ([Transitland](https://www.transit.land/feeds/f-delfi~de)). Für Leichte Sprache gelten die Regeln der DIN SPEC 33429 ([Uni Würzburg](https://www.uni-wuerzburg.de/en/news-and-events/news/detail/news/klao-start-up/)).

**Korpus-Strategie (Einschätzung).** Ein lokales LLM unter Apache 2.0 schreibt Satzrahmen mit Platzhaltern für alle Kombinationen aus rund 30 Ursachen, 10 Auswirkungen und 8 Empfehlungen, je in zwei Stilen (Standard, Leichte Sprache). Die Werte stammen aus echten GTFS-Namen. So lernt das Modell Satzbau und Artikel, aber keine Zahlen. Die Schweizer Standardsätze wären die ideale Stilvorlage, wenn ihre Lizenz es erlaubt.

**Prior Art und Chip-Kontrast.** **Belegt:** Beschallungssysteme erzeugen Durchsagen heute per Sprachausgabe aus Vorlagen ([Funkwerk](https://funkwerk.com/wp-content/uploads/2025/03/Fahrgastinformation-blick-auf-das-grosse-ganze.pdf)). INIT hat bei DB Regio Bus Baden-Württemberg automatisierte Störungs- und Fahrgastinformation eingeführt ([INIT](https://www.initse.com/ende/news-resources/knowledge-database/press-releases/2025/automated-incident-management-and-passenger-information-system-for-db-regio-bus-baden-wuerttemberg/), gesperrt). Die DB investiert bis Ende 2027 **50 Mio. €** in bessere Kundenkommunikation, darunter die KI-Assistentin „Kiana“ für Störungen und Verspätungen ([ZDFheute](https://www.zdfheute.de/panorama/bahn-information-ki-kunden-hilfe-100.html); [CIO](https://www.cio.de/article/4194310/deutsche-bahn-investiert-50-millionen-in-it-und-ki.html)). Ob die DB Texte generativ schreibt, ist nicht belegt. DB Regio übersetzt Störungsinfos mit SUMM AI in Leichte Sprache, als Web-Anwendung ([IHK München](https://www.ihk-muenchen.de/magazin/unternehmen/unternehmen-in-oberbayern/klare-worte-dank-ki.html)). **Einschätzung:** Der Kontrast ist „Cloud-Programm für Millionen“ gegen „Satz vom Chip, offline“. Jeder ÖPNV-Profi kennt das Schema Ursache–Auswirkung–Empfehlung und kann jeden Satz selbst beurteilen.

**Messgröße.** Grammatik ok (Urteil von zwei Lesern auf 100 Sätzen); Faktentreue (jede Linie, jeder Halt, jede Minutenzahl stimmt mit dem Datensatz); Länge (Ziel 60–130 Zeichen); Zeit pro Satz auf dem Board; Zusatz: Anteil der Sätze, die auf die Vorlage zurückfallen.

**LinkedIn-Demo-Satz.** „Die Bahn steckt 50 Mio. € in KI für bessere Störungsinfos. Dieser Chip mit 35 KB RAM schreibt den Störungstext offline – und jede Zahl stimmt.“

**Hauptrisiko.** Der Einwand „Das schafft auch eine Vorlage mit printf“. Die Antwort muss sichtbar sein: viele Kombinationen, zwei Stile aus einem Datensatz, korrekte Artikel und Fälle. Zweites Risiko: Deutsche Fälle nach Präpositionen („zwischen dem“, „ab der“) brauchen Genus-Angaben in der Tabelle.

### Idee 2 – Ladesäule erklärt, warum das Laden endete

**Szene und Gerät.** Ein Display an einer Wallbox oder AC-Säule, für die Demo ein Board neben einem OCPP-Simulator. Nach dem Abbruch erscheint statt „Fehler 001“ ein Satz.

**Eingabe → Ausgabe.** Eingabe: OCPP-Fehlercode (`errorCode`, `vendorErrorCode`) plus Ladestand, Leistung, Energie, Dauer. Ausgabe:
„Laden beendet. Ihr Auto hat bei 80 % gestoppt. Das liegt meist an einer Grenze im Fahrzeug, nicht an der Säule.“
„Laden nicht möglich: Der Stecker ist nicht verriegelt. Bitte Stecker fest einstecken und neu starten.“
„Die Säule ist zu warm und lädt nur mit 11 kW. Nach dem Abkühlen geht es wieder schneller.“

**Modell vs. Tabelle.** Die Diagnose („Grenze im Fahrzeug“, „nicht verriegelt“) ist Inhalt und kommt aus einer Tabelle Code → Ursache → Empfehlung. Das Modell formuliert sie und baut den Satz. Prozent, kW und kWh kommen aus Platzhaltern.

**Quellen und Lizenz.** **Belegt:** Ladepunkte melden Fehler per OCPP-StatusNotification. Die US-Initiative ChargeX empfiehlt eine Mindestliste von Fehlercodes ([INL ChargeX MREC](https://inl.gov/chargex/mrec); [Flipturn](https://www.getflipturn.com/blog/understanding-ocpp-error-codes)). Die eigentliche Liste lag auf einem gesperrten Host (mrec.evgo.com). Die OCPP-Spezifikation steht unter **CC BY-ND 4.0** ([OCA Certification Procedure](https://openchargealliance.org/wp-content/uploads/2026/07/01.-Certification-Procedure-v362_final.pdf)). **Einschätzung:** Code-Namen als Fakten plus eigene deutsche Erklärungen sind nutzbar, übersetzte Spezifikationsprosa nicht. Standortfakten liefert das Ladesäulenregister der BNetzA unter **CC BY 4.0** ([BNetzA](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/E-Mobilitaet/Ladesaeulenkarte/start.html)). Einen offenen Datensatz echter OCPP-Logs mit Ergebnis fand keine der Recherchen.

**Korpus-Strategie (Einschätzung).** Eine selbst geschriebene Tabelle mit 20 bis 40 Fehlerklassen (MIT). Ein lokales Apache-2.0-LLM schreibt je Klasse 200 bis 500 Varianten mit Platzhaltern ({SOC}, {KW}, {KWH}, {MIN}). Echte Logs einer eigenen Wallbox machen die Demo glaubwürdig.

**Prior Art und Chip-Kontrast.** **Belegt:** Laut P3 gelingen **86 %** der CCS-Ladevorgänge, etwa jeder siebte scheitert ([P3](https://p3-group.com/Insights/charging-success-rate/)). Neun von zehn Fahrern hatten schon Ladefehler ([elektroauto-news](https://www.elektroauto-news.net/news/laden-in-deutschland-jeder-fuenfte-vorgang-scheitert)). Im November 2026 bildete sich ein Bündnis für bessere Ladequalität in Deutschland ([electrive](https://electrive.com/2026/11/29/broad-alliance-aims-to-improve-charging-quality-for-evs-in-germany)). Typischer Herstellertext heute: „Not able to charge. Please call for support.“ ([Alfen](https://aceservice.alfen.com/en-us/knowledgebase/article/KA-01293)). **Einschätzung:** Der Controller steckt ohnehin in der Säule. Der Satz kommt auch im Funkloch der Tiefgarage.

**Messgröße.** Grammatik ok; Faktentreue (Prozent, kW, kWh exakt wie im Log; Ursache passt zum Code); Länge 60–120 Zeichen; Zeit pro Satz; zusätzlich ein Lesetest mit Laien: „Wissen Sie jetzt, was Sie tun sollen?“

**LinkedIn-Demo-Satz.** „Jeder siebte Schnellladevorgang scheitert. Diese Säule sagt dir in einem Satz, warum – berechnet auf einem Chip mit 35 KB RAM.“

**Hauptrisiko.** Datenmangel. Ohne echte Logs wirkt die Demo gestellt. Dazu kommt: Die Diagnose selbst ist oft unklar, weil die Signale auf Fahrzeug, Säule und Backend verteilt sind ([electrive](https://www.electrive.com/2026/03/25/charging-success-rate-a-new-metric-to-make-ev-charging-more-reliable/)). Das Modell darf keine Ursache raten.

### Idee 3 – Auskunft-Stele „Wer darf was womit?“

**Szene und Gerät.** Eine Stele oder Box in Verleihstation, Radladen, Fahrschule oder am Messestand. Tastatur oder Handy-Eingabe über WLAN-Hotspot, Antwort auf dem Display.

**Eingabe → Ausgabe.** Eingabe ist eine Frage. Lexikon und Fragen-Verstehen machen daraus Objekt und Beziehung, die Tabelle liefert den Wert. Ausgabe:
„Ein S-Pedelec ist ein Kleinkraftrad. Sie brauchen Klasse AM oder B, einen Helm und ein Versicherungskennzeichen.“
„E-Scooter dürfen Sie ab 14 Jahren fahren. Viele Verleiher verlangen aber 18.“
„Das weiß ich leider nicht. Ich kenne nur Regeln für Rad, Pedelec, Scooter und Moped.“

**Modell vs. Tabelle.** Das Modell schreibt den Antwortsatz um ein bis drei Fakten herum und verbindet sie („aber“, „und“). Klassen, Alter, Tempo und Fahrzeugnamen kommen aus der Tabelle. Die Ablehnung („Das weiß ich nicht“) ist ein eigener Satztyp.

**Quellen und Lizenz.** **Belegt:** Gesetze und Verordnungen sind nach **§ 5 Abs. 1 UrhG gemeinfrei** ([gesetze-im-internet.de](https://www.gesetze-im-internet.de/urhg/__5.html)). Ein S-Pedelec bis 45 km/h ist ein Kleinkraftrad mit Klasse AM oder B, Helmpflicht und Versicherungskennzeichen ([Stadt Tübingen](https://www.tuebingen.de/radfahren/34044/43211.html)). E-Scooter dürfen ab 14 Jahren gefahren werden, Verleiher verlangen oft 18 ([HUK](https://www.huk.de/fahrzeuge/ratgeber/news/e-scooter-alter.html)). Teile der eKFV-Novelle gelten ab **01.03.2027** ([BMV](https://www.bmv.de/SharedDocs/DE/Artikel/StV/Strassenverkehr/elektrokleinstfahrzeuge-verordnung-faq-novelle.html)). Wikidata ist **CC0** ([Wikidata:Licensing](https://www.wikidata.org/wiki/Wikidata:Licensing)). Variante Haltestelle: Fahrplan aus DELFI-GTFS (**CC BY 4.0**).

**Korpus-Strategie (Einschätzung).** Das Regelwissen-Paket hat unter 300 Fakten in rund 2 KB. Je Beziehung (Führerschein, Mindestalter, Helm, Tempo, Radweg) schreibt ein lokales LLM 100 bis 300 Antwortrahmen mit Platzhaltern, dazu Sätze für Ablehnung und Rückfrage.

**Prior Art und Chip-Kontrast.** **Belegt:** Ein Handbuch-Assistent „TinyGPT at the Edge“ braucht auf dem Raspberry Pi Pico über **200 Sekunden** pro Antwort ([Projektseite](https://science.ecosyste.ms/projects/190629)). Bremerhaven hat seit 2017 Haltestellen mit Sprachmodul. Die Kosten gelten dort als Hemmnis ([Interreg Europe](https://interregeurope.eu/good-practices/integrated-text-to-speech-module-loudspeaker-and-wireless-push-button-at-bus-stops-for-visititors)). **Einschätzung:** Der Kontrast ist „ein ehrliches ‚weiß ich nicht‘ statt Raten“ und eine Antwort in rund 20 Sekunden statt Minuten.

**Messgröße.** Grammatik ok; Faktentreue (jeder Wert wie in der Tabelle, kein Fakt außerhalb); Anteil richtiger Ablehnungen bei Fragen außerhalb der Tabelle; Länge; Zeit pro Antwort.

**LinkedIn-Demo-Satz.** „Selbst Fachmedien verwechseln Pedelec und S-Pedelec. Dieser Chip nicht – er antwortet in einem ganzen Satz und erfindet nichts.“ (Beispiel für den Fehler: [PC-Welt](https://www.pcwelt.de/?p=1176699) schreibt dem S-Pedelec keine Helmpflicht zu, alle anderen Quellen widersprechen.)

**Hauptrisiko.** Am wenigsten „Wow“ als Textgenerierung, weil die Antworten kurz sind und nah an der heutigen Frage-Antwort-Demo liegen. Regeln ändern sich, deshalb braucht jeder Fakt ein Stand-Datum.

### Idee 4 – Reiseführer an der Strecke

**Szene und Gerät.** Eine Box mit GPS und Display im Regionalbus, im Ausflugszug oder auf dem Fahrrad. Nähert sich das Fahrzeug einem Ort, schreibt der Chip einen Satz dazu.

**Eingabe → Ausgabe.** Eingabe: GPS-Position → nächster Ort aus der Tabelle mit zwei bis drei Fakten. Ausgabe (Werte nur beispielhaft):
„Links sehen Sie die Burg Teck. Sie steht auf einem Berg der Schwäbischen Alb.“
„Gleich überqueren wir den Neckar. Er fließt bei Mannheim in den Rhein.“
„Nächster Halt ist Kirchheim unter Teck. Die Stadt hat rund 41.000 Einwohner.“

**Modell vs. Tabelle.** Das Modell schreibt die Einleitung („Links sehen Sie“, „Gleich überqueren wir“) und verbindet die Fakten. Namen, Jahreszahlen, Höhen und Einwohnerzahlen kommen aus Platzhaltern. Die Richtung (links/rechts) berechnet die Firmware.

**Quellen und Lizenz.** **Belegt:** Wikidata ist **CC0** ([Wikidata:Licensing](https://www.wikidata.org/wiki/Wikidata:Licensing)). Wikivoyage-Texte stehen unter **CC BY-SA 4.0** ([de.wikivoyage](https://de.wikivoyage.org/wiki/Wikivoyage:LB)). Ob Share-Alike auf Modellgewichte durchschlägt, nennt Wikimedia selbst „ungeklärt“ ([Meta](https://meta.wikimedia.org/wiki/Artificial_intelligence/Guidelines)). OSM-Positionen fallen unter die ODbL. Ein trainiertes Modell gilt nach OSMF-Leitlinien als Produced Work mit Namensnennung ([OSMF Attribution](https://osmfoundation.org/wiki/Attribution)).

**Korpus-Strategie (Einschätzung).** Fakten aus Wikidata, Stil angelehnt an Wikivoyage, aber neu geschrieben von einem lokalen Apache-2.0-LLM. Wenige Satzmuster je Objektart (Burg, Fluss, Stadt, Bahnhof). Wikipedia-Prosa direkt ist für ein 0,6M-Modell zu vielfältig.

**Prior Art und Chip-Kontrast.** **Belegt:** GPS-gesteuerte Kommentarsysteme für Busse sind verbreitet, etwa HearoGuide mit bis zu 32 Sprachen und VoiceMap ([headsets.at](https://headsets.at/en/gps-audio-tour-systems/); [VoiceMap](https://voicemap.me/partner/bus_train_boat_tours)). Die DB-Audioguides melden Sehenswürdigkeiten anhand des Fahrplans ([iphone-ticker](https://www.iphone-ticker.de/unterhaltsame-reisebegleiter-die-audioguides-der-deutschen-bahn-68365/)). Alle spielen vorproduzierte Inhalte ab. **Einschätzung:** Der Chip erzeugt den Satz aus Fakten, auch im Funkloch auf dem Land.

**Messgröße.** Grammatik ok; Faktentreue (Name und Zahl wie in Wikidata); Länge; Zeit pro Satz im Verhältnis zur Fahrzeit bis zum Objekt (der Satz muss fertig sein, bevor die Burg vorbei ist).

**LinkedIn-Demo-Satz.** „Kein Netz im Regionalbus? Dieser Chip kennt die Strecke und schreibt den Reiseführer live – ohne Cloud, ohne Aufnahme.“

**Hauptrisiko.** Die meisten Namen und Zahlen aller fünf Ideen, lange Eigennamen füllen den 104-Zeichen-Kontext. Fachlich der geringste Schmerzpunkt: schön, aber kein Problem des Kerngeschäfts.

### Idee 5 – Fahrtbericht und Fahrercoach

**Szene und Gerät.** Ein Logger im Lieferwagen, am E-Bike oder am Lastenrad. Nach der Fahrt erscheint ein kurzer Bericht mit einem Tipp.

**Eingabe → Ausgabe.** Eingabe: Fahrtdaten (km, Höhenmeter, Akkuverbrauch, starke Bremsungen, Leerlauf), Bewertung per Schwellwert in der Firmware. Ausgabe:
„Heute 23 km mit 310 Höhenmetern. Du hast 41 % Akku gebraucht, meist im Eco-Modus.“
„Drei starke Bremsungen auf der B27. Mehr Abstand spart Sprit und Nerven.“
„Ruhige Fahrt ohne starkes Bremsen. Nur 12 Minuten Leerlauf. Weiter so!“

**Modell vs. Tabelle.** Das Modell schreibt Lob, Tipp und Satzbau. Alle Zahlen und Straßennamen kommen aus Platzhaltern. Ob gelobt oder gewarnt wird, entscheidet die Firmware, nicht das Modell. Vergleiche („mehr als letzte Woche“) rechnet ebenfalls die Firmware.

**Quellen und Lizenz.** **Belegt:** comma2k19 enthält GNSS-, CAN- und IMU-Daten unter **MIT** ([GitHub](https://github.com/commaai/comma2k19)). **Einschätzung:** Eigene Fahrten sind am glaubwürdigsten. Ein E-Bike-Motorbus ist meist proprietär, ein eigener GPS-Logger umgeht das.

**Korpus-Strategie (Einschätzung).** Fahrtdatensätze aus eigenen Logs und comma2k19, je Ereignisklasse (Bremsen, Leerlauf, Tempo, Höhenmeter) Satzrahmen vom lokalen LLM, zwei Tonlagen (Du/Sie).

**Prior Art und Chip-Kontrast.** **Belegt:** Fahrer zogen aus Telematik erzeugtes Text-Feedback anderen Formen vor ([Braun et al., ENLG 2015](https://aclanthology.org/W15-4726/)). SaferDrive erzeugt wöchentliche Berichte per App und verbesserte messbar das Fahrverhalten, vor allem bei Tempoverstößen ([core.ac.uk](https://core.ac.uk/download/146487433.pdf)). Weitere Arbeiten: DrivingBeacon ([ACL 2022](https://aclanthology.org/2022.nlg4health-1.1)) und Lokalisierung von Coaching-Texten ([INLG 2026](https://aclanthology.org/2026.inlg-long.60/)). Strava „Athlete Intelligence“ schreibt per generativer KI Zusammenfassungen unter Aktivitäten ([Strava](https://support.strava.com/hc/en-us/articles/26786795557005-Athlete-Intelligence-on-Strava)). Kritiker nennen das „pointless“ ([Cycling Weekly](https://www.cyclingweekly.com/news/strava-says-its-new-ai-feature-is-not-a-novelty-but-i-think-its-pointless)). Bosch bietet einen KI-Assistenten nur in der App, also in der Cloud ([Bosch eBike Flow 1.36](https://www.bosch-ebike.com/at/produkte/ebike-flow-app/updates/version-1-36)). **Einschätzung:** Kontrast „Feedback direkt im Fahrzeug, Daten verlassen es nie“.

**Messgröße.** Grammatik ok; Faktentreue (jede Zahl wie im Log); passt die Tonlage zur Bewertung (kein Lob bei fünf Vollbremsungen); Länge; Zeit pro Bericht.

**LinkedIn-Demo-Satz.** „Strava braucht die Cloud für einen Satz über deine Tour. Mein Lastenrad schreibt ihn selbst – auf einem Chip mit 35 KB RAM.“

**Hauptrisiko.** Der Strava-Einwand „nett, aber sinnlos“. Der Nutzen muss im Coaching liegen, wie bei SaferDrive, nicht in der Zusammenfassung.

## Vergleich: Störung und Ladesäule führen beim Schmerzpunkt

Die Tabelle ist durchgehend **Einschätzung** auf Basis der Belege oben. „Hoch“ ist gut für das Projekt, außer beim Aufwand.

| | Fachrelevanz / Schmerzpunkt | Textqualität realistisch bei 0,6M | Datenlage | Wow für Fachpublikum | Aufwand | Nähe zum Baukasten |
|---|---|---|---|---|---|---|
| **1 Störungs-Anzeiger** | **Sehr hoch** (DB 50 Mio. €, Dauerthema) | **Hoch**: geschlossenes Vokabular, festes Schema | Mittel: Schema offen, Standardsätze gesperrt, GTFS CC BY 4.0 | **Sehr hoch** | Mittel | Mittel (Datensatz statt Frage) |
| **2 Ladesäule** | **Sehr hoch** (86 % Erfolg, Bündnis 2026) | **Hoch**: wenige Fehlerklassen | Niedrig: keine offenen Logs, Codes selbst schreiben | Hoch | Mittel bis hoch | Mittel |
| **3 Auskunft-Stele** | Mittel | **Sehr hoch**: kurze Antworten | **Hoch**: gemeinfrei, CC0, schon recherchiert | Mittel | **Niedrig** | **Sehr hoch** (Lexikon, Fragen, Tabelle) |
| **4 Reiseführer** | Niedrig bis mittel | Mittel: viele Namen, mehr Vielfalt | Hoch: Wikidata CC0 | **Hoch** (emotional) | Mittel (GPS dazu) | Hoch (Fakten über Objekte) |
| **5 Fahrtbericht** | Mittel bis hoch (Flotten) | Hoch: formelhaft | Mittel: comma2k19, eigene Logs | Mittel | Mittel | Mittel |

**Einschätzung.** Die Tabelle zeigt einen Zielkonflikt. Die Ideen mit dem größten Schmerzpunkt (1, 2) haben die schwächere Datenlage. Die Idee mit der besten Datenlage (3) hat den kleinsten Wow-Effekt als Textgenerierung. Idee 1 hat das beste Gesamtbild, weil das Schema öffentlich ist und Daten sich synthetisch erzeugen lassen.

## Sieben Regeln halten jede Zahl richtig

**Regel 1: Zahlen und Namen nie frei erzeugen.** **Belegt:** Data-to-Text-Modelle erreichen teils nur etwa 20 % faktische Korrektheit ([LREC 2022](https://aclweb.org/anthology/2022.lrec-1.745.pdf)). Vorlagen und symbolische Systeme machen weniger inhaltliche Fehler ([INLG 2024](https://aclanthology.org/2024.inlg-main.47.pdf)).

**Regel 2: Platzhalter statt Werte.** **Belegt:** Delexikalisierung, also Platzhalter für Werte, die nach der Generierung gefüllt werden, macht robust gegen unbekannte Werte ([arXiv 2004.02077](https://arxiv.org/pdf/2004.02077)). TempLM verbindet Vorlagen-Treue mit Modell-Flüssigkeit ([arXiv 2205.11055](https://arxiv.org/pdf/2205.11055)). **Einschätzung:** Bei einem Zeichenmodell ist jeder Platzhalter ein reserviertes Zeichen. Innerhalb freier Generierung sperrt eine Maske alle Ziffern. Wörter aus einer geschlossenen Liste (Ursachen, Fehlerarten) darf das Modell schreiben, die Prüfung kontrolliert sie aber.

**Regel 3: Top-p, niedrige Temperatur, Wiederholungssperre, Maximallänge.** **Belegt:** Greedy- und Beam-Suche erzeugen „fade und seltsam repetitive“ Texte, reines Sampling wird unzusammenhängend. Nucleus-Sampling (Top-p) ist der Kompromiss ([Holtzman et al., ICLR 2020](https://arxiv.org/abs/1904.09751)). Greedy-Fortsetzungen wiederholen etwa 43 % der n-Gramme, Menschen 0,5 % ([Welleck et al.](https://arxiv.org/pdf/1908.04319)). **Einschätzung:** Dazu eine harte Grenze von etwa 150 Zeichen und ein erzwungenes Satzende.

**Regel 4: Automatische Faktenprüfung mit Fallback.** **Belegt:** RotoWire schlägt vor, Fakten im erzeugten Text per Extraktion zu prüfen, weil BLEU Fehler versteckt ([Wiseman et al.](https://aclanthology.org/D17-1239/)). Auslassen ist auf sauberen E2E-Daten der häufigste Fehler ([ACL W19-8639](https://aclanthology.org/W19-8639.pdf)). **Einschätzung:** Vor der Anzeige prüft die Firmware, ob jeder Pflichtwert genau einmal vorkommt und kein fremder Wert auftaucht. Sonst einmal neu erzeugen, danach eine feste Vorlage zeigen. Die Fallback-Quote gehört in jede Messung.

**Regel 5: Ein enger, sauberer Korpus.** **Belegt:** In einer Studie auf TinyStories zählt Qualität mehr als Menge. 25 % Duplikate helfen leicht (+0,87 %), 100 % Duplikate schaden stark (−40 %) ([arXiv 2411.15821](https://arxiv.org/pdf/2411.15821)). Sauberere Trainingsdaten verbesserten bei E2E die inhaltliche Korrektheit stark ([ACL W19-8639](https://aclanthology.org/W19-8639.pdf), Zuordnung unsicher). Ein deutsches TinyStories-Pendant gibt es als Community-Projekt unter Apache 2.0, ohne veröffentlichte Auswertung ([SkySyrup/tinystories_german](https://huggingface.co/datasets/SkySyrup/tinystories_german/blob/main/README.md), gesperrt). Mobilitäts-Ableger von TinyStories fand die Recherche nicht. Karpathys „baby GPT“ (4 Schichten, Breite 128) zeigt nach 3 Minuten auf der CPU auf 1 MB Shakespeare „einen Hauch“ von Struktur ([nanoGPT](https://github.com/karpathy/nanoGPT)). **Einschätzung:** Das sind nach eigener Rechnung rund 0,79M Parameter, also UltraTinys Größenordnung. Faustregel für den PoC: 1 bis 10 MB deduplizierter Text, also 10.000 bis 100.000 Kurztexte. Mehr Vielfalt bei den Werten ist wichtiger als mehr Satzrahmen. Das ist eine Hochrechnung und sollte mit 1, 3 und 10 MB gemessen werden.

**Regel 6: Generator-LLM lokal und mit passender Lizenz.** **Belegt:** Gemma 4 steht unter Apache 2.0 ([Google Open Source Blog](https://opensource.googleblog.com/2026/03/gemma-4-expanding-the-gemmaverse-with-apache-20.html)), Qwen3 ebenso ([heise](https://heise.de/-10367567)), beim späteren Qwen3.8 nur das 27B-Modell ([eWeek](https://www.eweek.com/news/alibaba-qwen3-8-27b-license-apac-china/)). gpt-oss steht unter Apache 2.0 mit Usage Policy ([OpenAI](https://help.openai.com/en/articles/11870455-gpt-oss-models-open-weight-models)). Llama erlaubt Training anderer Modelle mit seinen Ausgaben erst ab 3.1, mit Namensnennung ([Meta Llama FAQ](https://developer.meta.com/ai/faq/)).

**Regel 7: Offen sagen, was das Modell tut.** **Einschätzung:** Im Post und im README klar trennen: „Die Fakten schlägt der Chip nach. Das Modell schreibt nur den Satz.“ Das ist kein Eingeständnis, sondern das Neue an der Demo. Leichte Sprache ist dabei ein Geschenk: Kurze Sätze und kleiner Wortschatz liegen einem kleinen Modell besonders.

## Was Demos dieser Art viral macht – und wie weit der Rekord trägt

**Belegt.** Die Welle im August 2026 kam von slvDev: ein Modell mit 28,9M Parametern auf einem ESP32-S3 für 8–10 $ mit **9,88 Token/s** ([README](https://raw.githubusercontent.com/slvDev/esp32-ai/main/README.md)). Berichtet haben Tom's Hardware, TechRadar, CNX Software, Hackster und The Register ([Tom's Hardware](https://www.tomshardware.com/tech-industry/artificial-intelligence/ai-developer-runs-28-9-million-parameter-model-on-usd10-esp32-s3-microcontroller-uses-googles-per-layer-embeddings-technique-stores-table-on-16mb-flash-memory); [TechRadar](https://www.techradar.com/au/pro/the-next-age-of-llms-dev-gets-a-small-llm-running-at-10-tokens-a-second-locally-on-a-usd10-microcontroller)). Auf Hacker News kam der Beitrag laut Spiegelseite auf rund 253 Punkte. Hauptkritik dort: Für das gleiche Geld gibt es einen Linux-Rechner mit mehr RAM ([prismix.dev](https://prismix.dev/news/0c8bd8e44146), Aggregator). Das Modell schreibt Geschichten, beantwortet aber keine Fragen; die Presse nannte das als Einschränkung ([The Register](https://www.theregister.com/a/5283088), nur Such-Auszug). Ähnlich verbreitet hat sich Llama 2 auf Windows 98 mit einem Pentium II und 128 MB RAM ([Tom's Hardware](https://www.tomshardware.com/tech-industry/artificial-intelligence/ai-language-model-runs-on-a-windows-98-system-with-pentium-ii-and-128mb-of-ram-open-source-ai-flagbearers-demonstrate-llama-2-llm-in-extreme-conditions); [PCGH](https://www.pcgameshardware.de/Kuenstliche-Intelligenz-Hardware-279517/News/Llama-Windows-98-LLM-Extrembedingungen-1462624/)). Bei einem C64-Projekt bemerkten Kommentatoren, dass im Repository kein 6502-Code lag ([HN-Spiegel](https://hn.nuxt.dev/item/47839645)).

**Einschätzung.** Drei Dinge wiederholen sich. **Eine Kontrastzahl** in der Überschrift (10 $, 1997, 128 MB). Für UltraTiny: „35 KB RAM“. **Text, der sich live aufbaut**, als kurzes Video. 5 Zeichen/s sind dafür ideal, weil man mitlesen kann. **Offener Code** mit nachprüfbarem Benchmark, denn fehlender Code kostet Glaubwürdigkeit. Die Nützlichkeit war bei den Vorbildern zweitrangig. Für ein Fachpublikum aus der Mobilität dreht sich das: Hier ist der echte Anwendungsfall der Unterschied zu den Kindergeschichten. Die Faktenprüfung beantwortet zugleich die erwartbare Kritik („Halluziniert das nicht?“).

**Der Anspruch „kleinste Hardware“.** **Belegt:** Das kleinste llama2.c-Modell (260K Parameter) braucht auf dem ESP32-S3 mindestens rund 1 MB RAM ([Hackaday](https://hackaday.com/2024/09/07/large-language-models-on-small-computers/), nur Such-Auszug). TinyTinyLM bringt ein Modell mit rund 180K Parametern auf einen ESP32 ohne PSRAM ([Hackster](https://www.hackster.io/aditya-ganeshgudi/tinytinylm-running-a-transformer-language-model-on-a-esp32-94a024)). Auf dem Commodore 64 lief ein Transformer mit rund 25.000 Parametern, aber mit etwa 60 Sekunden pro Token ([aitoolly](https://aitoolly.com/ai-news/article/2026-04-21-soul-player-c64-implementing-a-real-25000-parameter-transformer-on-a-1-mhz-commodore-64), Aggregator). **Einschätzung:** Eine Demo auf einem ESP8266 fand keine der Recherchen. Ehrlich formuliert lautet der Anspruch: „Das kleinste dokumentierte Sprachmodell-Gerät, das lesbaren deutschen Text in Lesegeschwindigkeit schreibt.“ Nicht „das kleinste Sprachmodell aller Zeiten“: Der C64 hat ähnlich wenig RAM, und Zeichen-RNNs auf ESP8266 oder ATtiny ließen sich nicht ausschließen. Im Post besser „meines Wissens“ schreiben und zur Gegenprobe einladen. Das erzeugt Kommentare statt Widerspruch.

## Fazit

Die Recherche dreht die Frage aus der letzten Runde zurück. Nicht die Wahrscheinlichkeit pro Token ist der Kern, sondern ein lesbarer Satz, der nichts erfindet. Das geht auf diesem Chip, wenn man die Aufgabe richtig schneidet: Die Tabelle weiß, das Modell formuliert, die Prüfung wacht. Diese Arbeitsteilung ist zugleich die stärkste Botschaft an Fachleute. Sie zeigt, wie generative KI in sicherheitsnaher Fahrgast- und Kundeninfo eingesetzt werden kann, ohne Halluzinationen zu riskieren.

**Mein Favorit ist Idee 1, der Störungs-Anzeiger.** Er trifft den lautesten Schmerzpunkt im ÖPNV, die Textsorte passt fast ideal zu einem kleinen Modell, und mit Leichter Sprache zeigt derselbe Datensatz zwei Stile. Das ist das sichtbarste Argument gegen „das kann printf auch“. **Zweiter Platz ist Idee 2, die Ladesäule**: ebenso starker Schmerzpunkt und eine griffige Zahl (86 %), aber ohne echte Logs droht die Demo gestellt zu wirken. Wer schnell und sicher starten will, beginnt mit Idee 3, weil Lexikon, Fragen-Verstehen und Regelwissen schon da sind, und setzt den Anzeiger als zweiten Schritt darauf. Offen bleiben die gesperrten Primärquellen (vor allem die Schweizer Ereignistexte und die ChargeX-Liste), die Lizenz der Standardsätze und jeder Beleg dafür, welche Idee beim Fachpublikum tatsächlich am besten ankommt. Die Wahl liegt beim Projektinhaber.
