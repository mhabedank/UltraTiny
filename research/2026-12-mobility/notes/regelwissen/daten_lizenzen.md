# Offene deutsche/europäische Mobilitätsdatensätze für eine kleine Offline-Faktentabelle (Stand Dezember 2026)

Hinweis zur Methode: In dieser Session waren Direktabrufe der Primärseiten gesperrt (data.deutschebahn.com, opendatacommons.org, govdata.de und kba.de lieferten DNS-Fehler wegen der Netzwerk-Allowlist). Alle Aussagen stützen sich deshalb auf Web-Suchergebnisse mit Snippets aus den unten verlinkten Seiten. Wo nur Sekundärquellen vorlagen, steht das dabei. Vor einer Lizenzentscheidung sollten die Primärseiten noch einmal direkt geprüft werden.

## 1. Welche Datensätze gibt es, unter welcher Lizenz?

### Takeaway
Ohne Attributionspflicht und ohne Lizenzrisiko sind nur Wikidata (CC0) und amtliche Normtexte (§ 5 Abs. 1 UrhG: StVO, FeV, BKatV und die zugehörigen Verkehrszeichen) nutzbar. Die meisten amtlichen Datensätze stehen unter CC BY 4.0 (DB-Stationsdaten, DELFI-GTFS, Ladesäulenregister, Eurostat) oder unter DL-DE-BY 2.0 (Destatis). Beide Lizenzen erlauben die Weitergabe in einem MIT-Binary, verlangen aber Quellenvermerke. Die heutige Lizenz-Whitelist des Projekts (MIT, CC0, gemeinfrei) deckt sie nicht ab. OSM (ODbL, Share-alike) sowie KBA und BASt (Lizenz nicht bestätigt) sind die riskanten Fälle.

### Cited Findings

**Wikidata**
- Strukturierte Daten in den Namensräumen Main, Property und Lexeme stehen unter CC0. Text in anderen Namensräumen steht unter CC BY-SA 4.0. Wikidata vermeidet Daten, die nicht CC0-fähig sind. — [Wikidata:Licensing](https://www.wikidata.org/wiki/Wikidata:Licensing)
- Die Dumps (Main, Property, Lexeme, EntitySchema; CC0) sind ausdrücklich für private oder kommerzielle Nutzung und für Offline-Nutzung gedacht. — [Wikidata:Database download (Archiv 2022)](https://webcf.waybackmachine.org/web/20220322162328/https://www.wikidata.org/wiki/Special:MyLanguage/Wikidata:Database_download); [Wikidata:Data access](https://www.wikidata.org/wiki/Wikidata:Data_access)
- Kritische Stimme, keine Policy: Ein Meta-Essay hält CC0 für ungeeignet für Crowdsourcing-Inhalte. — [Meta: User:Amgine/On CC0](https://meta.wikimedia.org/wiki/User:Amgine/On_CC0)

**DB-Stationsdaten (StaDa / RIS::Stations, DB InfraGO, früher DB Station&Service)**
- Das Paket `db-stations` gibt an, die Daten seien von Deutsche Bahn unter CC BY 4.0 veröffentlicht worden, mit Quelle in den Datensätzen „Stationsdaten“ und „Haltestellen“ auf data.deutschebahn.com. (Sekundärquelle) — [GitHub derhuerst/db-stations](https://github.com/derhuerst/db-stations); [npm db-stations](https://npmjs.com/package/db-stations)
- Eine neuere Paketversion nennt als Quelle die „RIS::Stations and StaDa APIs (DB InfraGO, CC BY 4.0 and OpenStreetMap Contributors)“. Die Mischung mit OSM-Daten ist zu beachten. — [unpkg db-stations@5.0.2 readme](https://app.unpkg.com/db-stations@5.0.2/files/readme.md)
- Der DB-Datensatz „Betriebsstellen“ (DS100-Kürzel) steht laut Drittprojekt ebenfalls unter „CC BY 4.0 Deutsche Bahn AG“. — [GitHub fourplusone/ds100](https://github.com/fourplusone/ds100)
- Historisch hat die CC-BY-Attributionspflicht OSM an der Übernahme gehindert; DB bot eine Ausnahme an (Datum unklar). — [OSM-Tagebuch Nakaner](https://api.openstreetmap.org/user/Nakaner/diary/36323)
- DB InfraGO betreibt „5.400 Bahnhöfe“. Ein Jahresbericht nennt 5.411 bzw. 5.401; die Zuordnung zu den Jahren ist im Snippet unklar. — [deutschebahn.com: DB InfraGO AG](https://www.deutschebahn.com/de/konzern/konzernprofil/konzernunternehmen/db-infrago-ag-12598696); [DB25 InfraGO Bericht](https://ir.deutschebahn.com/fileadmin/Deutsch/2026/Toechter_2025/DB25_InfraGO_web.pdf)
- Nur am Rande: Laut bahnhof.de wird „am 17. November 2026 aus bahnhof.de das neue DB Info“. Portale und URLs ändern sich also gerade. — [bahnhof.de Datenschutzhinweis DB Info](https://www.bahnhof.de/datenschutz/dbinfo-datenschutzhinweis-website)

**DELFI / gtfs.de (Soll-Fahrplandaten ÖPNV/SPNV)**
- Der deutschlandweite DELFI-GTFS-Feed (Herausgeber DELFI e.V., über opendata-oepnv.de) steht unter CC BY 4.0. Pflichtvermerk: „Data source: DELFI e.V.“. Kommerzielle Nutzung und abgeleitete Produkte sind erlaubt. Der Feed umfasst rund 100 Betreiber. — [Transitland f-delfi~de](https://www.transit.land/feeds/f-delfi~de)
- gtfs.de-Feeds werden als „data provided by DELFI e.V.“ gelistet. Mindestens ein Feed (Deutschland „nv_free“) verweist aber auf die NVBW-Lizenzseite statt auf CC BY. Die Lizenz muss also pro Feed geprüft werden. — [Mobility Database mdb-1090](https://mobilitydatabase.org/feeds/gtfs/mdb-1090); [Mobility Database mdb-1089](https://mobilitydatabase.org/feeds/gtfs/mdb-1089)
- Regionale Feeds haben unterschiedliche Lizenzen. VRS nutzt z. B. Datenlizenz Deutschland Zero 2.0. — [VRS Open Data Service](https://www.vrs.de/en/future-mobility/for-companies/open-data-service)
- Seit 1. April 2020 stellt DELFI einen bundesweiten GTFS-Feed bereit, damals mit ca. 75 % Abdeckung (ältere Angabe). — [GitHub fredlockheed/db-fv-gtfs](https://github.com/fredlockheed/db-fv-gtfs)

**Bundesnetzagentur Ladesäulenregister**
- Die Ladesäulenkarten-Seite nennt die Lizenz „Creative Commons Namensnennung 4.0 International“ (CC BY 4.0). Vorgeschlagener Quellenvermerk: „Bundesnetzagentur.de“. Die Daten dürfen kostenlos heruntergeladen und gespeichert werden. — [BNetzA Ladesäulenkarte](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/E-Mobilitaet/Ladesaeulenkarte/start.html); [BNetzA Downloads](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/E-Mobilitaet/DownloadundKontakt.html?nn=686258)
- Aktuelle Dateien: „Liste der Ladesäulen“ als XLSX (28 MB) und CSV (51 MB) sowie „Ladeinfrastruktur in Zahlen“ (Stand 1. bzw. 30. September 2026). Dazu kommt ein Webservice mit täglich aktualisierten Daten. — [BNetzA Downloads](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/E-Mobilitaet/DownloadundKontakt.html?nn=686258)
- **Widerspruch:** Das allgemeine Impressum nennt CC BY-ND 4.0 DE (keine Bearbeitung) und trägt den Copyright-Vermerk 1998–2023. Das wirkt veraltet. Die datensatzspezifische CC-BY-4.0-Angabe ist maßgeblicher, sollte aber bestätigt werden. — [BNetzA Impressum Ladesäulen](https://www.bundesnetzagentur.de/DE/Service/Impressum/Impressum_Ladesaeulen/start.html); [impressum-lsr](https://www.bundesnetzagentur.de/impressum-lsr)

**Destatis / GENESIS-Online (Verkehrsstatistik)**
- Die Statistikdaten dürfen unter der Datenlizenz Deutschland 2.0 weiterverwendet werden; das Open-Definition-Gremium erkennt sie als offene Lizenz an. Die Nutzung ist kostenlos und ohne Registrierung möglich, auch über die REST/JSON-API. — [Destatis Copyright GENESIS-Online](https://www.destatis.de/DE/Service/Impressum/copyright-genesis-online.html); [Destatis GENESIS API](https://www.destatis.de/DE/Service/OpenData/genesis-api-webservice-oberflaeche.html)
- Gewünschter Vermerk: „Statistisches Bundesamt (Destatis), Genesis-Online, [Abrufdatum]; Datenlizenz by-2-0“ mit Link auf govdata.de/dl-de/by-2-0. Bei eigenen Berechnungen kommt „eigene Berechnung/eigene Darstellung“ hinzu. — [Destatis Copyright GENESIS-Online](https://www.destatis.de/DE/Service/Impressum/copyright-genesis-online.html)

**Datenlizenz Deutschland – Namensnennung 2.0 (dl-de/by-2-0)**
- „Jede Nutzung ist unter den Bedingungen dieser Lizenz zulässig.“ Der Quellenvermerk muss enthalten: den Bereitsteller, den Hinweis „dl-de/by-2-0“ mit Verweis auf den Lizenztext und einen Verweis auf den Datensatz (URI). Wer die Daten verändert, muss das im Vermerk kenntlich machen. Eine Share-alike-Klausel gibt es nicht. — [BKG PDF Datenlizenz Deutschland v2.0](https://daten.gdz.bkg.bund.de/produkte/dtk/vk2500-lrk/2019/datenlizenz_deutschland_v2_0.pdf); [SPDX DL-DE-BY-2.0](https://spdx.org/licenses/DL-DE-BY-2.0.html)

**Mobilithek (Nationaler Zugangspunkt, früher MDM)**
- Viele Datensätze sind Open Data und frei weiterverwendbar. Andere sind zugangsbeschränkt und brauchen eine Registrierung; die Lizenz gilt pro Datensatz. Offene Daten aus dem BMV-Geschäftsbereich werden automatisch an GovData weitergeleitet. — [BMV Mobilithek](https://www.bmv.de/SharedDocs/DE/Artikel/G/mobilithek.html); [IHK Schwaben Mobilitätsdatengesetz](https://www.ihk.de/schwaben/produktmarken/mobilitaet/mobilitaetsdatengesetz-6981304)
- In der Praxis sind DL-DE-BY-2.0, CC BY 4.0 und CC0 üblich. Das belegt aber nur eine regionale BW-Vorlage, nicht die Mobilithek selbst. — [RP Baden-Württemberg Mobilitätsdaten](https://rp.baden-wuerttemberg.de/tr/themen/verkehr/mobilitaetsdaten/)

**KBA (Kraftfahrt-Bundesamt)**
- Das KBA veröffentlicht Bestandsstatistiken nach Fahrzeugart, Marke, Antrieb, Kraftstoff und Emissionsklasse. — [IHK Konstanz zu KBA-Statistiken](https://www.ihk.de/konstanz/standortpolitik/verkehrsnetze/hinweise-hilfen/verkehrsstatistiken-des-kraftfahrt-bundesamtes-4982584)
- Eine KBA-Tabelle von 2018 erlaubte Vervielfältigung und Verbreitung, auch auszugsweise, nur mit Quellenangabe. Das ist keine benannte offene Lizenz und eine alte Angabe. — [Fahrzeugzulassungen 2018 (PDF-Kopie)](https://oldtimer-veranstaltung.de/images/pdf/Fahrzeugzulassungen-2018.01.01.pdf)
- Bestand am 1.1.2024: 60.680.636 Kfz. — [mobiflip](https://www.mobiflip.de/?p=477377)

**BASt Verkehrszählungen**
- Automatische Dauerzählstellen gibt es seit 1975. Die Länder übermitteln Stundenwerte quartalsweise an die BASt. Die Straßenverkehrszählung 2025 umfasst über 12.500 Zählstellen. Ausgewählte Kennwerte stehen kostenlos online. — [BASt Traffic surveys](https://www.bast.de/EN/Traffic_Engineering/Subjects/traffic-surveys.html?nn=1835124); [BMV Straßenverkehrszählung 2025](https://www.bmv.de/SharedDocs/DE/Artikel/StB/strassenverkehrszaehlung-2025.html)

**Eurostat**
- Rechtsgrundlage ist der Kommissionsbeschluss 2011/833/EU. Die EU-eigenen Inhalte stehen unter CC BY 4.0. Ausgenommen sind Daten Dritter (nur nicht-kommerziell nutzbar), mitverantwortete Publikationen sowie Logos und Marken. — [Eurostat Copyright notice](https://ec.europa.eu/eurostat/help/copyright-notice); [Eurostat Statistics Explained: Copyright/licence policy](https://ec.europa.eu/eurostat/statistics-explained/index.php/Copyright/licence_policy); [Beschluss 2011/833/EU](https://eur-lex.europa.eu/eli/dec/2011/833/oj)
- **Widerspruch:** Ein Statistics-Explained-PDF von 2021 verlangt für kommerzielle Weiterverbreitung eine vorherige Erlaubnis. Die aktuelle Hilfeseite sagt das nicht mehr. — [Eurostat SE PDF](https://ec.europa.eu/eurostat/statistics-explained/SEPDF/cache/2059.pdf)

**OpenStreetMap (ODbL 1.0)**: siehe Frage 2.

**Gesetze (StVO, FeV, BKatV) und Verkehrszeichen**
- § 5 Abs. 1 UrhG: „Gesetze, Verordnungen, amtliche Erlasse und Bekanntmachungen sowie Entscheidungen und amtlich verfasste Leitsätze“ genießen keinen urheberrechtlichen Schutz. Für andere amtliche Werke nach Abs. 2 gelten das Änderungsverbot und die Quellenangabepflicht (§§ 62, 63 UrhG). Abs. 3 nimmt private Normwerke wie DIN-Normen aus, auf die Gesetze nur verweisen. — [gesetze-im-internet.de § 5 UrhG](https://www.gesetze-im-internet.de/urhg/__5.html); [Bundestag WD 10-045/20](https://www.bundestag.de/resource/blob/817174/WD-10-045-20-pdf-3-.pdf)
- StVO, FeV und BKatV sind Rechtsverordnungen und fallen damit unter Abs. 1. Die Verkehrszeichen sind Teil der StVO (Anlagen 1–4, § 39 ff.). — [StVO § 39](https://www.gesetze-im-internet.de/stvo_2013/__39.html)
- Wikimedia-Commons-Dateien für Verkehrszeichen werden als gemeinfrei geführt, weil sie Teil des Verkehrszeichenkatalogs bzw. der StVO sind oder sich auf § 5 Abs. 1 UrhG stützen. Teilweise kommt zusätzlich CC0 hinzu. — [Commons-Spiegel Zeichen 264](https://download.osmand.net/wiki/File:Zeichen_264.svg); [Commons-Spiegel Bild 1 StVO 1956](https://download.osmand.net/wiki/File:Bild_1_-_Allgemeine_Gefahrstelle,_StVO_1956.svg); [Commons: Copyright rules Germany](https://blogs.ashmolean.org/commons.wikimedia.org/wiki/Commons_Copyright_rules_by_territory/Germany.html)

**EU-/UNECE-Fahrzeugklassen (M, N, O, L)**
- Die Klassen M, N und O sind in Art. 4 und Anhang I der VO (EU) 2018/858 definiert. Ein Fahrzeug gilt nur dann als N1, wenn alle Kriterien erfüllt sind; sonst ist es M1. Die konsolidierte EUR-Lex-Fassung ist nur ein Dokumentationswerkzeug, verbindlich ist das Amtsblatt. — [EUR-Lex VO 2018/858](https://eur-lex.europa.eu/eli/reg/2018/858); [legislation.gov.uk Anhang I](https://legislation.gov.uk/eur/2018/858/annex/I/part/A)

### Inferences
- Die EU-Klassendefinitionen sind Rechtsakte. Ihr Fakteninhalt („M1 = Pkw mit höchstens 8 Sitzplätzen außer dem Fahrersitz“) ist ohnehin nicht urheberrechtsfähig, und die EU-Wiederverwendungspolitik (2011/833/EU) erlaubt die Weiterverwendung. Das ist risikoarm, eine EUR-Lex-Lizenzseite wurde aber nicht direkt geprüft.
- Die UNECE-Dokumente R.E.3 und S.R.1 wurden nicht recherchiert. Die EU-Definitionen beruhen inhaltlich darauf und reichen als Quelle.
- Fakten aus StVO und BKatV (Höchstgeschwindigkeiten, Zeichennummer → Bedeutung, Bußgeldregelsätze, Führerscheinklassen nach FeV § 6) sind nach § 5 Abs. 1 UrhG frei. Rechtlich passen sie damit in die heutige Kategorie „gemeinfrei“.

### Gaps
- Die Lizenzseiten von data.deutschebahn.com, govdata.de, opendatacommons.org und kba.de waren in dieser Session nicht erreichbar (Netzwerk-Allowlist). Die exakten Lizenztexte der DB-Stationsdaten und der KBA-Nutzungsbedingungen sind deshalb nicht primär bestätigt.
- Für KBA- und BASt-Daten wurde keine benannte offene Lizenz (DL-DE o. ä.) gefunden. Bis zur Klärung sind sie als „unklar“ einzustufen und nach Projektregel nicht zu verwenden.
- Mobilithek hat keine einheitliche Lizenz. Ein Lizenzkatalog des Portals wurde nicht gefunden.

## 2. Pflichten: Attribution, Share-alike, „Datenbank“ vs. „Produced Work“

### Takeaway
CC BY 4.0 und DL-DE-BY 2.0 verlangen nur einen Quellenvermerk, z. B. in einer NOTICE- oder ATTRIBUTION-Datei neben dem MIT-Binary. Sie erzwingen keine Lizenz für das Gesamtwerk, die heutige Whitelist müsste aber um „CC BY 4.0 / DL-DE-BY 2.0 mit Attribution“ erweitert werden. Die ODbL ist für ein Wissens-Image ungeeignet. Ein kompiliertes Triple-Image ist sehr wahrscheinlich eine „Derivative Database“ (eine maschinenlesbare, abfragbare Faktensammlung) und kein „Produced Work“. Damit fiele das Image beim Veröffentlichen unter ODbL-Share-alike.

### Cited Findings
- ODbL: Ein „Produced Work“ ist ein Werk (Bild, audiovisuelles Material, Text, Töne), das aus der Nutzung des Ganzen oder eines wesentlichen Teils der Datenbankinhalte entsteht. — [OSM Wiki Produced Work Guideline](https://wiki.openstreetmap.org/wiki/Open_Data_License/Produced_Work_-_Guideline); [OSMF Community Guideline Produced Work](https://osmfoundation.org/wiki/Community_Guidelines/Produced_Work_-_Guideline)
- Ein Produced Work unterliegt nicht dem Share-alike von § 4.4 (§ 4.5). Bei öffentlicher Nutzung braucht es aber einen Hinweis, dass Inhalte aus der Datenbank stammen. Zudem gilt die zugrunde liegende abgeleitete Datenbank dann als „Publicly Used“ und unterliegt Share-alike (§ 4.4(c)), muss also unter ODbL angeboten werden. — [OSM Wiki Use Cases](https://wiki.openstreetmap.org/wiki/Open_Data_License/Use_Cases); [OSM Wiki Community Guidelines](https://wiki.openstreetmap.org/wiki/Open_Data_License/Community_Guidelines)
- Ob ein Ergebnis (z. B. eine Vektorkarte) ein Produced Work oder eine Datenbank ist, legt die ODbL-Definition nicht fest. Das entscheiden Gerichte, geprägt durch die Community-Guidelines. — [OSM Wiki Produced Work Guideline](https://wiki.openstreetmap.org/wiki/Open_Data_License/Produced_Work_-_Guideline)
- Die ODbL gilt nicht für Programme, die zur Erstellung oder zum Betrieb der Datenbank dienen. Der Code eines Projekts bleibt also MIT, das Daten-Image wäre der Problemfall. — [hypothes.is Annotation ODbL-Text](https://hypothes.is/users/ldodds)
- Nach einem Forumskommentar (nicht offiziell) gelten bei der Kombination von DL-DE-BY-Datensätzen die Bedingungen beider gleichzeitig. — [OSM Community: DL-DE-BY 2.0](https://community.openstreetmap.org/t/lizenz-deutschland-namensnennung-version-2-0/75020)
- Die DL-DE-BY 2.0 hat keine Share-alike-Klausel. Pflicht ist nur der Quellenvermerk mit Änderungshinweis. — [BKG PDF Datenlizenz Deutschland v2.0](https://daten.gdz.bkg.bund.de/produkte/dtk/vk2500-lrk/2019/datenlizenz_deutschland_v2_0.pdf)
- CC BY 4.0 (z. B. Eurostat) erlaubt Teilen und Bearbeiten mit Namensnennung. — [Eurostat Copyright notice](https://ec.europa.eu/eurostat/help/copyright-notice); [BNetzA Ladesäulenkarte](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/E-Mobilitaet/Ladesaeulenkarte/start.html)

### Inferences
- Ein UTKI- oder UTNY-Image mit (Objekt, Relation, Wert)-Tripeln ist strukturell eine Datenbank, auch kompiliert und binär. Ein „Produced Work“ wäre eher eine einzelne generierte Antwort, ein Bild oder Text. OSM-Fakten im Image würden deshalb sehr wahrscheinlich Share-alike für das gesamte Daten-Image auslösen; das Image wäre dann ODbL statt MIT. Das ist eine Einschätzung, keine Rechtsberatung.
- Ob die Gewichte eines trainierten Modells ein Produced Work sind, ist ungeklärt. Für das Projekt reicht die Empfehlung, OSM komplett zu meiden.
- CC BY 4.0 und DL-DE-BY 2.0 sind mit einem MIT-Binary vereinbar, wenn eine NOTICE-Datei mitgeliefert wird. Der Quellenvermerk muss mit den Daten weitergegeben werden, Downstream-Nutzer erben die Pflicht. Das ist eine Regeländerung gegenüber der heutigen Whitelist (Constitution-Thema).
- Reine Einzelfakten wie „Köln Hbf hat 11 Bahnsteiggleise“ sind urheberrechtlich nicht schutzfähig. Geschützt sein kann die Datenbank als Ganzes (Sui-generis-Recht nach §§ 87a ff. UrhG) bei Entnahme wesentlicher Teile. Eine kleine handkuratierte Auswahl mit Quellenvermerk ist daher sehr risikoarm. Diese Abgrenzung ist nicht quellenbelegt und gehört zu den Gaps.

### Gaps
- Der Originaltext der ODbL 1.0 (§§ 4.4–4.6) wurde nicht direkt abgerufen (opendatacommons.org gesperrt). Die Wiedergabe stammt aus dem OSM-Wiki.
- Zum Sui-generis-Datenbankrecht (§ 87b UrhG, „wesentlicher Teil“) bei kleinen Auszügen wurde keine Rechtsquelle recherchiert.

## 3. Größe, Kapazität im Image, Änderungsfrequenz

### Takeaway
Bei 7,5 Byte pro Fakt passen in 25 KB etwa 3.400 Fakten, in 50 KB etwa 6.800 und in 100 KB etwa 13.600. Die Rohdatensätze sind fast alle viel größer (GTFS, Ladesäulen) und ändern sich täglich bis jährlich. Sie taugen nur als kuratierte Teilmengen bzw. Aggregate.

### Cited Findings
- DB-Bahnhöfe: etwa 5.400 Stationen. — [deutschebahn.com DB InfraGO](https://www.deutschebahn.com/de/konzern/konzernprofil/konzernunternehmen/db-infrago-ag-12598696)
- Ladesäulenregister: CSV mit 51 MB, Webservice mit täglicher Aktualisierung, Statistikstand September 2026. — [BNetzA Downloads](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/E-Mobilitaet/DownloadundKontakt.html?nn=686258)
- DELFI-GTFS: bundesweit, rund 100 Betreiber. Stopp- und Linienzahlen ließen sich nicht belegen. — [Transitland f-delfi~de](https://www.transit.land/feeds/f-delfi~de)
- BASt: über 12.500 Zählstellen bei der SVZ 2025, Stundenwerte quartalsweise. — [BMV SVZ 2025](https://www.bmv.de/SharedDocs/DE/Artikel/StB/strassenverkehrszaehlung-2025.html); [BASt](https://www.bast.de/EN/Traffic_Engineering/Subjects/traffic-surveys.html?nn=1835124)
- KBA-Bestand: jährlicher Stichtag 1. Januar (z. B. 60.680.636 Kfz am 1.1.2024). — [mobiflip](https://www.mobiflip.de/?p=477377)

### Inferences (eigene Rechnung)
- Kapazität: 25.000/7,5 ≈ 3.333, 50.000/7,5 ≈ 6.667, 100.000/7,5 ≈ 13.333. Bei 1 MB mappbarem Flash wären es theoretisch etwa 140.000 Fakten, ohne Index-Overhead.
- Alle ~5.400 DB-Stationen mit je 2–3 Relationen (Bundesland, Kategorie, Bahnsteiganzahl) ergäben ~11.000–16.000 Fakten, also ~80–120 KB. Machbar, aber nur an der Obergrenze. Sinnvoll wären die ~80–150 großen Fernverkehrsknoten mit ~5 Relationen: ~500–750 Fakten, ~4–6 KB.
- Stabilität: Normtexte (StVO-Zeichen, FeV-Klassen, BKatV-Regelsätze) ändern sich selten, nur per Novelle. EU-Fahrzeugklassen sind sehr stabil. Wikidata-Fahrzeugmodelle und Flughäfen sind relativ stabil. DB-Stationen ändern sich halbjährlich bis jährlich. GTFS ändert sich wöchentlich bis täglich, das Ladesäulenregister täglich. Diese beiden eignen sich nur als Jahresaggregat („Anzahl Ladepunkte in Bayern, Stand 1.9.2026“).

### Gaps
- Die genauen Datensatzgrößen (Zeilen) für StaDa, DELFI-GTFS und die Wikidata-Abfragen (z. B. Anzahl der deutschen Bahnhöfe oder Automodelle mit Eigenschaften) wurden nicht ermittelt.

## 4. Welche Quellen eignen sich am besten für kleine, stabile, prüfbare Faktenmengen?

### Takeaway
Erste Wahl ohne Änderung der Lizenzregeln sind Normtexte nach § 5 UrhG (StVO-Verkehrszeichen und ihre Bedeutung, Tempolimits, FeV-Führerscheinklassen, BKatV-Bußgelder), die EU-Fahrzeugklassen (VO 2018/858) und Wikidata (CC0: Fahrzeugmodelle, Hersteller, Flughäfen, große Bahnhöfe, Linien). Zusammen sind das gut 1.000–3.000 Fakten. Nach einer Erweiterung der Whitelist um CC BY 4.0 und DL-DE-BY 2.0 mit NOTICE-Datei kommen DB-Stationsdaten (Teilmenge), Destatis- und Eurostat-Aggregate sowie Ladesäulen-Aggregate hinzu. Nicht nutzen: OSM (ODbL-Share-alike), KBA und BASt (Lizenz unbestätigt), GTFS-Rohdaten (zu groß, zu volatil, Lizenz pro Feed).

### Cited Findings
- Normtexte sind nach § 5 Abs. 1 UrhG gemeinfrei. — [gesetze-im-internet.de § 5 UrhG](https://www.gesetze-im-internet.de/urhg/__5.html)
- Wikidata steht unter CC0 und ist ausdrücklich für Offline- und kommerzielle Nutzung gedacht. — [Wikidata:Licensing](https://www.wikidata.org/wiki/Wikidata:Licensing)
- Die Verkehrszeichengrafiken sind auf Commons als gemeinfrei bzw. CC0 eingestuft. — [Commons-Spiegel Zeichen 264](https://download.osmand.net/wiki/File:Zeichen_264.svg)
- Destatis-Daten sind unter DL-DE-BY 2.0 frei weiterverwendbar, mit Vermerk. — [Destatis Copyright GENESIS-Online](https://www.destatis.de/DE/Service/Impressum/copyright-genesis-online.html)

### Inferences
- Empfohlene Rangfolge nach Eignung (Lizenz × Stabilität × Prüfbarkeit):
  1. **StVO-Verkehrszeichen** (Zeichennummer, Name, Bedeutung, Kategorie): einige hundert Fakten, gemeinfrei, sehr stabil.
  2. **FeV-Fahrerlaubnisklassen** (AM, A1, A2, A, B, BE, C1 … mit Mindestalter, zulässigem Gewicht, Leistung): ~100–200 Fakten, gemeinfrei.
  3. **EU-Fahrzeugklassen M/N/O/L**: ~50–100 Fakten.
  4. **Wikidata**: Automodelle (Hersteller, Bauzeitraum, Klasse), deutsche Flughäfen (IATA, Ort), Fernbahnhöfe (Bundesland, Eröffnung), Verkehrsunternehmen. Gut prüfbar über Q-IDs, als Dump- oder SPARQL-Snapshot mit Datum einfrierbar.
  5. Mit CC-BY-Freigabe: DB-StaDa-Teilmenge sowie Destatis- und Eurostat-Kennzahlen (Jahreswerte).
- Bei BKatV-Bußgeldern Vorsicht: Die Beträge ändern sich durch Novellen. Ein Stichtag muss im Image vermerkt sein.

### Gaps
- Für Wikidata wurde die Abdeckung bzw. Qualität deutscher Mobilitätsobjekte (z. B. Vollständigkeit der Bahnhofs-Eigenschaften) nicht gemessen.
- Ein separater Lizenzhinweis für den Verkehrszeichenkatalog (VzKat) der BASt bzw. des BMV wurde nicht geprüft. Die Gemeinfreiheit wird aus der StVO-Anlage abgeleitet.
