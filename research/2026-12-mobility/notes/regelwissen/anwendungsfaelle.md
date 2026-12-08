# Mobility-Anwendungsfälle für ein winziges Offline-QA-Gerät (UltraTiny, ESP8266) und Prior Art

Hinweis zur Methode: Recherche Stand 08.12.2026 über Websuche. Direkte Seitenabrufe auf adac.de und hackster.io waren in dieser Sitzung vom Netzwerk blockiert (Host nicht erlaubt). Angaben von dort stammen aus Such-Zusammenfassungen und sollten vor einer Veröffentlichung an der Originalseite geprüft werden. Alles mit „Einschätzung“ ist mein eigenes Urteil, keine Quelle.

## Welche Mobilitätsdomänen haben die Form „Objekt × Eigenschaft“ und sind stabil? (Rangliste der Kandidaten)

### Takeaway
Am besten passen Rechts- und Normtabellen mit wenigen, benannten Objekten und festen Eigenschaften: Führerscheinklassen, Zweirad- und Elektrokleinstfahrzeug-Typen (Pedelec, S-Pedelec, E-Scooter …), Verkehrszeichen, Tempolimits nach Fahrzeugart, Ladestecker und Reifenkennzeichnung. Schwach passen alles mit Live-Daten (Fahrplan, Verspätung), schnell veraltende Produktdaten (E-Auto-Modelle) und Domänen, bei denen das „Objekt“ kein Name, sondern eine Situation ist (Bußgeldkatalog).

### Cited Findings

**Führerscheinklassen (FeV)**
- Der ADAC führt eine Übersicht aller Klassen „von Motorrad bis Lkw – inklusive Mindestalter, Erweiterungen und Besonderheiten“ — [ADAC Führerscheinklassen Überblick](https://www.adac.de/verkehr/rund-um-den-fuehrerschein/klassen/ueberblick)
- Beispielwerte: AM (Kleinkrafträder bis 50 cm³, max. 45 km/h) ab 15 Jahren; A1 (bis 125 cm³, max. 11 kW) ab 16; A2 (bis 35 kW) ab 18; BF17 ab 17 — laut Ratgebern im Suchergebnis, u. a. [bussgeldkatalog.org Führerscheinklassen](https://www.bussgeldkatalog.org/fuehrerscheinklassen/), [carwow](https://www.carwow.de/automagazin/verkehrsregeln/fuehrerschein/fuehrerscheinklassen)
- DE: Mindestalter 24 Jahre laut kommunaler Übersicht — [Stadt Heilbronn PDF](https://www.heilbronn.de/fileadmin/daten/stadtheilbronn/formulare/Buergerservice_A-Z/Fuehrerscheinangelegenheiten/Uebersicht_Fuehrerscheinklassen_HN.pdf)
- Anzahl der Klassen uneinheitlich angegeben (16 bzw. 17, je nachdem ob BF17/L/T usw. mitgezählt werden) — Ratgeber im Suchergebnis; amtliche Grundlage ist § 6 FeV (nicht abgerufen).

**Zweiräder, Pedelec, S-Pedelec, E-Scooter (eKFV)**
- Pedelec (bis 25 km/h) gilt rechtlich als Fahrrad: kein Führerschein, keine Versicherungspflicht, keine Helmpflicht — [ADAC Pedelec/E-Bike](https://www.adac.de/rund-ums-fahrzeug/zweirad/fahrrad-ebike-pedelec/vorschriften-verhalten/pedelec-ebike)
- S-Pedelec (bis 45 km/h) ist Kleinkraftrad: Klasse AM (oder B), Mindestalter 16, Versicherungskennzeichen, Helmpflicht, Radweg grundsätzlich nicht erlaubt (Länderausnahmen) — [ADAC](https://www.adac.de/rund-ums-fahrzeug/zweirad/fahrrad-ebike-pedelec/vorschriften-verhalten/pedelec-ebike), [Stadt Tübingen: Was sind S-Pedelecs?](https://www.tuebingen.de/radfahren/34044/43211.html), [test.de](https://www.test.de/S-Pedelecs-Das-Risiko-radelt-mit-4417324-0/). Widerspruch: PC-Welt behauptet „keine Helmpflicht, keine Haftpflicht“ beim S-Pedelec — [pcwelt](https://www.pcwelt.de/?p=1176699); das ist nach allen anderen Quellen falsch.
- E-Scooter: Mindestalter 14 Jahre; Mietroller oft 18 (Anbieterregel) — [HUK Ratgeber, Stand 13.06.2026](https://www.huk.de/fahrzeuge/ratgeber/news/e-scooter-alter.html), [ADAC E-Scooter](https://adac.de/rund-ums-fahrzeug/elektromobilitaet/elektrofahrzeuge/e-scooter/)
- eKFV-Novelle: im Bundesgesetzblatt am 06.02.2026 verkündet; Artikel 1 seit 01.04.2026 in Kraft, übrige Artikel ab 01.03.2027 (Verhaltensregeln wandern in die StVO, Angleichung an Radverkehr, Blinker und zwei getrennte Bremsen für neu in Verkehr gebrachte Roller) — [BMV FAQ eKFV-Novelle](https://www.bmv.de/SharedDocs/DE/Artikel/StV/Strassenverkehr/elektrokleinstfahrzeuge-verordnung-faq-novelle.html), [Bundesrat Drucksache 535/25](https://dserver.bundestag.de/brd/2025/0535-25B.pdf)

**Verkehrszeichen (StVO)**
- Amtliche Zeichen stehen in Anlagen 1–3 (Gefahrzeichen Anlage 1, Nummernbereich 100–199; Vorschriftzeichen Anlage 2; Richtzeichen Anlage 3, Nummernbereich ca. 300–599); der Verkehrszeichenkatalog (VzKat) umfasst §§ 39–43 und Anlagen 1–4 StVO — [StVO Anlage 2](https://www.gesetze-im-internet.de/stvo_2013/anlage_2.html), [StVO Anlage 3](https://www.gesetze-im-internet.de/stvo_2013/anlage_3.html), [IHK Konstanz VzKat](https://www.ihk.de/konstanz/standortpolitik/verkehrsnetze/hinweise-hilfen/verkehrszeichenkatalog-3869758), [bussgeldkatalog.org Verkehrszeichen](https://www.bussgeldkatalog.org/verkehrszeichen/)
- VzKat zuletzt 2017 als Anlage zur VwV-StVO veröffentlicht; mit der StVO-Novelle vom 28.04.2020 kamen weitere Zeichen hinzu — [IHK Konstanz](https://www.ihk.de/konstanz/standortpolitik/verkehrsnetze/hinweise-hilfen/verkehrszeichenkatalog-3869758), [Wikipedia-nahe Zusammenfassung in OSM-Wiki](https://wiki.openstreetmap.org/wiki/de:Road_Signs)
- Über 20 Millionen aufgestellte Verkehrszeichen in Deutschland (ADAC-Schätzung, zitiert in Bundestagsdrucksache) — [Bundestag Drucksache 16/9967](https://dserver.bundestag.de/btd/16/099/1609967.pdf)

**Ladestecker**
- Typ 2 (Mennekes) ist EU-Standard für AC, bis 43 kW öffentlich, bis 22 kW privat; Typ 1 einphasig, ältere asiatische Fahrzeuge, ~7 kW; CCS (Combo 2) = Typ 2 + zwei DC-Pins, bis 350 kW; CHAdeMO verliert in Europa an Bedeutung, neue Säulen meist nur CCS; dazu Tesla/NACS, GB/T — [Verivox](https://www.verivox.de/elektromobilitaet/themen/steckertypen-elektrofahrzeuge/), [ADAC Steckertypen](https://www.adac.de/rund-ums-fahrzeug/elektromobilitaet/laden/elektroauto-ladekabel-steckertypen/), [Auto Bild](https://www.autobild.de/artikel/ladestecker-fuer-e-autos-typ-1-typ-2-ccs-chademo-schuko-cee-ratgeber-18771703.html), [Porsche Newsroom](https://newsroom.porsche.com/de_CH/produkte/e-performance-wiki/steckertypen-fuer-elektrofahrzeuge-34692.html)
- Die Höchstleistungen widersprechen sich zwischen Quellen stark (CCS: 120 / 170 / 350 kW; CHAdeMO: 50 bis 400 kW) — [homeandsmart](https://www.homeandsmart.de/ladestecker-ladekabel-ein-ueberblick), [leasingmarkt](https://www.leasingmarkt.de/magazin/elektro/e-auto-ladestecker), [Volkswagen](https://www.volkswagen.de/de/besitzer-und-service/magazin/elektromobilitaet/ladekabel-und-ladestecker-der-richtige-typ-fuer-ihr-elektroauto.html)

**Reifenkennzeichnung**
- Lastindex = maximale Last pro Reifen über genormte Tabelle (z. B. 94 → 670 kg); Geschwindigkeitsindex = Buchstabe (z. B. Q 160, T 190, H 210, V 240, W 270, Y 300 km/h); Winterreifen dürfen niedrigeren Index haben (Mindestwert Q) — [ADAC Lastindex](https://www.adac.de/rund-ums-fahrzeug/ausstattung-technik-zubehoer/reifen/reifenkauf/lastindex/), [ADAC Geschwindigkeitsindex](https://www.adac.de/rund-ums-fahrzeug/ausstattung-technik-zubehoer/reifen/reifenkauf/reifen-geschwindigkeitsindex/), [Pirelli Tragfähigkeitsindex](https://www.pirelli.com/tyres/de-de/pkw/fahrtipps/lesen/tragfaehigkeitsindex)

**EU-Fahrzeugklassen**
- VO (EU) 2018/858 Art. 4 definiert Klassen M (Personen), N (Güter), O (Anhänger); N1 bis 3,5 t; Abgrenzung N1/M1 über Kriterien in Anhang I Teil A (u. a. höchstens 6 Sitzplätze ohne Fahrer bei N1) — [EUR-Lex 2018/858](https://eur-lex.europa.eu/eli/reg/2018/858), [legislation.gov.uk Art. 4](https://www.legislation.gov.uk/eur/2018/858/article/4/data.htm), [Annex I Part A](https://legislation.gov.uk/eur/2018/858/annex/I/part/A)
- L-Klassen (L1e–L7e) fallen nicht unter 2018/858; nach meinem Wissen regelt sie VO (EU) 168/2013 — nicht verifiziert (siehe Gaps).

**Bußgeldkatalog**
- Der bundeseinheitliche Tatbestandskatalog (BT-KAT-OWI) fasst die Tatbestände der BKatV-Anlage zusammen; jede Tat hat eine Tatbestandsnummer, Spalte „FaP-Pkt“ nennt Punkte; Punkte im Fahreignungsregister des KBA — [bussgeldkatalog.org Tatbestandskatalog](https://www.bussgeldkatalog.org/tatbestandskatalog/), [BKatV gesetze-im-internet](https://www.gesetze-im-internet.de/bkatv_2013/BJNR049800013.html), [Hessen Bußgeldkatalog 2025 PDF](https://wirtschaft.hessen.de/sites/wirtschaft.hessen.de/files/2025-12/bussgeldkatalog_2025.pdf)

**Bahnhöfe**
- DB InfraGO ordnet Stationen Preisklassen zu, auf Basis von sechs Merkmalen (Bahnsteigkanten, Bahnsteiglänge, Reisende, Zughalte, Stufenfreiheit/Aufzüge, Servicepersonal), gewichtet z. B. Stufenfreiheit 5 %, Personal 15 %, Kanten/Reisende/Halte je 20 % — [DB InfraGO INB 2028 Zuordnungssystematik](https://www.dbinfrago.com/resource/blob/14000792/6446eecf8204c4cbec6cb5af114374b9/260818_INB_2028_Anlage_7-3-2-4-1-1_Zuordnungssystematik-Stationen_AeM-data.pdf)
- Eine Stationspreisliste 2027 (Bahnhof, Preisklasse, Bundesland) liegt als Anlage im BNetzA-Verfahren BK10-26-0060 vor — [BNetzA Anlage 3](https://www.bundesnetzagentur.de/DE/Beschlusskammern/1_GZ/BK10-GZ/2026/2026_0001bis0099/BK10-26-0060/Anlagen/BK10-26-0060_E_Anlage3_DL.pdf)

**Theorieprüfung**
- Offline-Theorietrainer existieren breit: ADAC-Führerschein-App „auch offline nutzbar“, 66 Fragebögen pro Klasse; Fragenkatalog gültig seit 01.04.2025 — [App Store: ADAC Führerschein](https://apps.apple.com/DE/app/id757770716), [Fahrschule.de 2026](https://apps.apple.com/de/app/fahrschule-de-2026/id413246093). Widersprüchliche Angaben, ob es im Oktober 2026 neue Fragen gab oder erst 2027 — [Führerschein 2026 GOLD](https://apps.apple.com/DE/app/id1423115391).

### Kandidatenliste (Einschätzung, gerankt nach Eignung für UltraTiny und für eine Fachdemo)

Legende Offline-Mehrwert: ++ echt, + plausibel, o Demo-Wert, – Handy macht es besser.

| # | Anwendungsfall | Wer fragt | Beispielfragen | Faktentabelle (Objekte × Relationen, ca.) | Offline/µC sinnvoll? |
|---|---|---|---|---|---|
| 1 | **„Was darf ich fahren?“ Kleinfahrzeuge**: Fahrrad, Pedelec, S-Pedelec, E-Bike (bis 25 ohne Treten), E-Scooter, Mofa, Moped/Kleinkraftrad, Lastenrad | Eltern, Jugendliche, Pendler, Verkäufer im Radhandel, Kommunen | „Ab wie viel Jahren darf man E-Scooter fahren?“, „Braucht ein S-Pedelec einen Helm?“, „Darf das S-Pedelec auf den Radweg?“, „Welchen Führerschein braucht ein Mofa?“ | ~8 Objekte × ~8 Relationen (Höchstgeschwindigkeit, Mindestalter, Führerschein, Helmpflicht, Versicherungskennzeichen, Radwegnutzung, Gehweg, Rechtsgrundlage) ≈ 60 Tripel | o/+ (Verleihstation, Radladen-Theke, Schule). Stark als Demo, weil die eKFV-Änderung zum 01.03.2027 ein aktueller Aufhänger ist und zeigt, wie das Gerät durch Neu-Flashen aktuell bleibt |
| 2 | **Führerscheinklassen** | Fahrschüler, Wohnmobil-/Transporter-Mieter, Arbeitgeber mit Fuhrpark, Fahrerlaubnisbehörde | „Ab wann darf ich A2 machen?“, „Wie schwer darf ein Anhänger mit B sein?“, „Was ist BF17?“, „Darf ich mit B ein 125er fahren?“ (B196) | ~17 Objekte × ~6 Relationen (Fahrzeuge, Mindestalter, zul. Gesamtmasse/Leistung, eingeschlossene Klassen, Befristung, Voraussetzung) ≈ 100 Tripel | o (Fahrschule, Behördenwartezimmer). Fachlich sauber prüfbar, klare Synonyme („Motorradführerschein“, „Lkw-Führerschein“) |
| 3 | **Tempolimits nach Fahrzeugart × Straßenart** | Fahrschüler, Gespannfahrer, Wohnmobil-Neulinge, ausländische Fahrer | „Wie schnell darf ein Lkw über 7,5 t außerorts?“, „Tempo mit Anhänger auf der Autobahn?“ | ~10 Fahrzeugarten × 3–4 Straßenarten (innerorts, außerorts, Kraftfahrstraße, Autobahn) ≈ 40 Tripel. Passt direkt auf UltraTinys Objekt × Sicht | + (im Fahrzeug, Wohnmobil). Quelle § 3 StVO (in dieser Recherche nicht abgerufen) |
| 4 | **Verkehrszeichen** | Fahrschüler, Zugezogene, Radfahrer | „Was bedeutet Zeichen 237?“, „Welche Nummer hat das Schild Spielstraße?“, „Was ist ein Vorschriftzeichen?“ | Einige hundert Zeichen (genaue Zahl offen) × 3–4 Relationen (Name, Kategorie/Anlage, Bedeutung, Nummer) ≈ 500–1000 Tripel | o. Schwäche: Zeichen sind visuell, der Nutzer kennt oft weder Name noch Nummer. Gut für Nummer → Bedeutung, schlecht für „das runde Schild mit rotem Rand“ |
| 5 | **Warn- und Kontrollleuchten im Fahrzeug** (Fahrzeughandbuch-Fakten) | Fahrer, Mietwagenkunden, Flottenfahrer | „Was heißt die gelbe Motorleuchte?“, „Darf ich mit roter Öldrucklampe weiterfahren?“ | ~30–50 Leuchten × 3–4 Relationen (Bedeutung, Farbe/Dringlichkeit, Handlung) ≈ 150 Tripel; modellspezifisch | ++ fachlich am besten begründet (Funkloch, Tiefgarage, kein Handy zur Hand), Prior Art: TinyGPT-Projekt für Fahrzeughandbuch auf ESP32 (siehe unten). Schwäche: Benennung von Symbolen in Text ist schwer, Haftungsfrage |
| 6 | **Ladestecker und Ladestandards** | E-Auto-Neulinge, Hotel/Parkhausbetreiber, Flottenmanager | „Welcher Stecker ist Typ 2?“, „Wie viel kW schafft CCS?“, „Ist CHAdeMO in Europa noch üblich?“ | ~7 Objekte (Schuko, CEE, Typ 1, Typ 2, CCS, CHAdeMO, NACS/Tesla, GB/T) × ~6 Relationen (Strom AC/DC, max. Leistung, Phasen, Verbreitung, Fahrzeuge) ≈ 45 Tripel | + an Ladepunkten in Tiefgaragen mit schlechtem Empfang. Achtung: Quellen widersprechen sich bei Leistungswerten; Werte sauber normativ (IEC 62196) belegen |
| 7 | **EU-Fahrzeugklassen** (M1–M3, N1–N3, O1–O4, L1e–L7e) | Flottenmanager, Zulassung, Förderantrag, Fachpublikum | „Was ist ein N1-Fahrzeug?“, „Welche Klasse ist ein Quad?“, „Wie schwer darf N2 sein?“ | ~20 Objekte × ~5 Relationen (Zweck, Masse, Sitzplätze, Rechtsgrundlage, passende Führerscheinklasse) ≈ 100 Tripel | o. Gute Demo für ein Fachpublikum, weil Laien das nicht wissen und Experten die Antworten sofort prüfen können |
| 8 | **Reifenkennzeichnung** (Lastindex, Geschwindigkeitsindex, ggf. Saisonsymbole) | Werkstatt, Reifenhandel, Fahrzeughalter | „Was bedeutet Lastindex 94?“, „Wie schnell darf ein H-Reifen?“ | ~70 Lastindizes + ~15 Speedindizes × 1–2 Relationen ≈ 100 Tripel | o/+ (Werkstatt, Reifenlager). Reine Nachschlagetabelle; spannender, wenn der Parser „205/55 R16 91V“ zerlegt (Abhängigkeit: Lexikon muss Codes erkennen) |
| 9 | **Bahnhöfe einer Region** (z. B. 50–200 Stationen eines Verkehrsverbunds) | Reisende, Menschen mit Mobilitätseinschränkung, Pendler | „Hat Bahnhof X einen Aufzug?“, „Ist Gleis 2 in Y stufenfrei?“, „Welche Linien halten in Z?“ | 100 Stationen × 5 Relationen (Preisklasse, Stufenfreiheit, Aufzug, Linien, WC, Personal) ≈ 500 Tripel | + an einer Infosäule ohne Netzanschluss oder als Barrierefreiheits-Hilfe; Daten ändern sich (Aufzugausfall ist live und nicht abbildbar) |
| 10 | **Bußgeldkatalog (Teilmenge)**, z. B. Tempoverstöße nach Bandbreite, Handy am Steuer, Rotlicht | Autofahrer, Fahrschüler | „Was kostet 21 km/h zu schnell innerorts?“, „Wie viele Punkte gibt Handy am Steuer?“ | Objekte sind Situationen, keine Namen; Teilmenge ~30 Tatbestände × 3 Relationen (Bußgeld, Punkte, Fahrverbot) ≈ 90 Tripel | o. Hohe Neugier (gute LinkedIn-Reichweite), aber Lexikon muss Zahlenbereiche abbilden (Rechnen, nicht Nachschlagen), und Haftungs-/Aktualitätsrisiko |
| 11 | **ÖPNV-Linien einer Stadt** (statisch: Linie → Endhalte, Verkehrsmittel, Takt-Kategorie) | Touristen, Neubürger | „Wohin fährt die Linie 5?“, „Ist die 100 ein Bus?“ | 30–80 Linien × 4 Relationen | – Fahrplanauskunft braucht Rechnen über Zeit und Live-Daten; Linien ändern sich jährlich; Handy und Aushang machen es besser |
| 12 | **Flughafen-/Bahnhofscodes** (IATA, DS100/RIL100) | Reisende, Bahnfans | „Wofür steht FRA?“, „Was ist der RIL100-Code von Köln Hbf?“ | Tausende Objekte × 2–3 Relationen | – trivial, Handy besser, wenig fachlicher Hebel. DS100 als Kuriosum für Bahn-Insider evtl. o |
| 13 | **E-Auto-Modelle** (Reichweite, Akku, Ladeleistung) | Kaufinteressierte | „Wie groß ist der Akku vom ID.3?“ | Viele Varianten, Werte ändern sich mit Modelljahr | – veraltet schnell, Herstellerangaben uneinheitlich, kein Offline-Bedarf |
| 14 | **Theoriefragen (amtlicher Fragenkatalog)** | Fahrschüler | „Wie viel Abstand bei 100 km/h?“ | Fragen sind keine Objekt-Eigenschaft-Paare | – Zahlreiche Offline-Apps decken das ab ([ADAC Führerschein-App](https://apps.apple.com/DE/app/id757770716)); Nutzungsrechte am Fragenkatalog unklar |

### Inferences
- Einschätzung: Die Kandidaten 1–3 bilden zusammen ein schlüssiges Themenpaket „Wer darf was womit wie schnell?“ (Fahrzeugtyp → Führerschein, Mindestalter, Helm, Tempo). Gemeinsames Objekt ist der Fahrzeugtyp, die Sichten sind Regeln. Das ist exakt UltraTinys Modell (Objekt × View → Wert) und mit < 300 Tripeln im RAM-/Flash-Budget.
- Einschätzung: Ein Mobilitätsexperte kann die Antworten von 1–3, 6 und 7 professionell prüfen, und die Fehlertoleranz (Tippfehler, Flexion: „S-Pedelecs“, „Pedelec's“, „E-Roller“ als Synonym von „E-Scooter“) ist gut sichtbar demonstrierbar.
- Einschätzung: Domänen, deren Objekte Situationen sind (Bußgeld) oder deren Werte sich täglich ändern (Fahrplan, Aufzugstatus), widersprechen dem Prinzip „Fakten, kein Schließen, keine Live-Daten“.

### Gaps
- Exakte Anzahl amtlicher Verkehrszeichennummern im aktuellen VzKat nicht gefunden.
- Mindestalter- und Gewichtswerte aller Führerscheinklassen nicht vollständig aus Primärquelle (§ 6, § 10 FeV) abgerufen; adac.de war blockiert.
- L-Fahrzeugklassen nach VO (EU) 168/2013 nicht verifiziert.
- Tempolimits nach § 3 StVO nicht abgerufen (bekannt, aber hier ohne Beleg).

## Prior Art: Offline-/Embedded-Wissensassistenten in der Mobilität

### Takeaway
Offline-Assistenten im Fahrzeug sind etabliert, aber auf Head-Unit-Hardware mit Sprachmodellen von hunderten MB bis Gigabyte, nicht auf Mikrocontrollern. Das nächste Gegenstück zu UltraTiny ist das Forschungsprojekt „TinyGPT at the Edge“ (Fahrzeughandbuch-QA auf ESP32/Pico), das bei langsamen Boards Antwortzeiten über 200 s zeigt. Maker-Projekte mit ESP8266 im ÖPNV sind fast durchweg Abfahrtsanzeigen mit Live-Daten, nicht Fragen-Antwort-Systeme.

### Cited Findings
**In-Car, kommerziell**
- Amazon Alexa Auto SDK 2.0 bekam eine „Local Voice Control“-Erweiterung für Offline-Betrieb; Begründung: Signalverlust in Tunneln, Parkhäusern, ländlichen Gebieten — [Amazon Developer Blog](https://developer.amazon.com/en-US/blogs/alexa/alexa-auto/2019/09/enabling-offline-access-to-alexa-in-vehicles-with-local-voice-control-extension-to-alexa-auto-sdk-v2-0)
- Toyota/Lexus nutzen Google Speech On-Device für einen Offline-Sprachassistenten ab Modelljahr 2023 (Tundra, Sequoia, Corolla) — [Motor1](https://www.motor1.com/news/615756/toyota-lexus-vehicles-google-cloud/), [Google Cloud Blog](https://cloud.google.com/blog/products/ai-machine-learning/speech-on-device-run-server-quality-speech-ai-locally)
- Cerence CaLLM Edge: eingebettetes Small Language Model (Phi-3-Familie, 3,8 Mrd. Parameter, 4-bit) für Head-Units, läuft ohne Konnektivität — [Cerence Pressemitteilung](https://investors.cerence.com/news-events/press-releases/detail/114/cerence-introduces-pioneering-embedded-small-language-model-purpose-built-for-automotive)
- BMW testet domänenspezifische SLMs statt LLMs für Sprachbefehle im Fahrzeug — [Google Cloud Blog: BMW SLMs](https://cloud.google.com/blog/topics/manufacturing/how-bmw-is-testing-slms-not-llms-for-in-vehicle-voice-commands)
- AWS-Beispiel: TinyLlama-1.1B für Fahrzeug-Sprachassistent, nach Feintuning und Quantisierung ~637 MB, 83 % korrekte Antworten auf eigenem Datensatz (Selbstangabe) — [AWS for Industries](https://aws.amazon.com/blogs/industries/software-defined-vehicles-genai-iot-the-path-to-ai-defined-vehicles)
- Paper „Optimizing Small Language Models for In-Vehicle Function-Calling“ (Phi-3 mini; Steuerung von Sitzheizung, Licht usw.) — [arXiv 2501.02342](https://arxiv.org/abs/2501.02342v1)
- Lkw: SAE-Paper 2025 zu einem eingebetteten Offline-Sprachassistenten (Wake-Word + Speech-to-Intent) für Nutzfahrzeuge; Prototyp zeigt Machbarkeit — [SAE Mobilus](https://saemobilus.sae.org/papers/ai-based-embedded-offline-voice-assistant-commercial-trucks-enhancing-driver-safety-hmi-design-2025-36-0078)
- Sensory, Picovoice: Wake-Word- und Befehlserkennung vollständig on-device (Herstellerangaben, z. B. < 100 ms) — [Sensory Automotive](https://www.sensory.com/automotive/), [Picovoice In-Car](https://picovoice.ai/use-cases/in-car-voice-control)
- Snips brachte 2018 seinen datenschutzorientierten Offline-Assistenten ins Auto — [TechCrunch](https://techcrunch.com/2018/02/22/snips-brings-its-privacy-focused-voice-assistant-to-cars)

**Mikrocontroller-Ebene**
- „TinyGPT at the Edge: A Small Language Model for Vehicle Manual Assistance“ (Flores, Costa, Silva): kleine GPT-Modelle auf Arduino Portenta H7, ESP32, Raspberry Pi Pico, Nano 33 BLE beantworten Fragen zum Fahrzeughandbuch offline; ESP32 „ausgewogen“, Pico < 100 mW aber Latenz > 200 s — [Projektseite science.ecosyste.ms](https://science.ecosyste.ms/projects/190629) (Code: GitHub conect2ai/tinygpt-slm; arXiv-ID nicht bestätigt)
- EmbBERT: Encoder-Sprachmodell für Mikrocontroller unter 2 MB Speicher (kein generatives QA) — [arXiv 2502.10001](https://arxiv.org/pdf/2502.10001v3)
- Übersicht „Tiny Language Models for Automation and Control“ — [PMC11902656](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11902656/)
- ESP32-S3 mit 8,9-Mio.-Parameter-QA-Modell offline (Domäne Espresso) — [Hugging Face esp32-ai-barista](https://huggingface.co/slvDev/esp32-ai-barista)

**Maker/ÖPNV**
- ESP8266-Projekte für ÖPNV sind Abfahrtsanzeigen mit WLAN-Abruf: Adafruit „Personalized ESP8266 Transit Clock“ (NextBus, 7-Segment) — [Adafruit](https://learn.adafruit.com/personalized-esp8266-transit-clock); KVV-Anzeige mit E-Paper und Deep-Sleep — [GitHub harbaum/kvv](https://github.com/harbaum/kvv); Finnland Digitransit-Schild — [GitHub stetro](https://github.com/stetro/digitransit-busstop-sign); Hackaday Bus Schedule Display — [hackaday.io 116394](https://Hackaday.io/project/116394-bus-schedule-display)
- Gegenbeispiel mit Offline-Fahrplan: Zürcher Tram-Abfahrtsanzeige auf ESP32-C6 speichert den Jahresfahrplan (fast 6.000 Einträge) im Flash, damit sie ohne Router läuft — [Hackster: Tram Departure Board](https://www.hackster.io/supertoub/tram-departure-board-1fcd47) (nur über Suchzusammenfassung, Seite selbst blockiert)

**Barrierefreie Fahrgastinformation (Deutschland)**
- BVG testete 2018/19 sprechendes Fahrzeug, sprechende Haltestelle und sprechende App; Kombination Fahrzeug + App passte am besten; 2026 Test „sprechende Busse“ auf Linie 186, Rollout Busse bis 2027, Tram bis 2028 — [BVG News 02.07.2026](https://www.bvg.de/de/unternehmen/ueber-uns/news-und-stories/2026-07-02-sprechende-busse), [BVG PM](https://www.bvg.de/de/unternehmen/medienportal/pressemitteilungen/pm-sprechende-busse)
- Halle (HAVAG/BIOS): akustisches Orientierungssystem an Haltestellen/Ampeln für Blinde — [ZfK](https://www.zfk.de/mobilitaet/oepnv/halle-havag-testet-orientierungssystem-fuer-blinde-und-sehbehinderte), [kommunal.de](https://kommunal.de/barrierefeiheit-sehbehinderte-bios-halle-vorreiter)

**Offline-Theorietrainer**
- ADAC-Führerschein-App offline nutzbar — [App Store](https://apps.apple.com/DE/app/id757770716)

### Inferences
- Einschätzung: Die Industrie löst „offline im Auto“ mit Sprachmodellen auf Head-Units (GB-Bereich, Infotainment-SoC). UltraTiny besetzt eine andere Nische: deterministisch, nachvollziehbar, kein Halluzinieren, ~35 KB RAM. Das ist ein sauberer Kontrast für einen LinkedIn-Post („Warum keine KI? Weil Regelwissen nicht geraten werden darf“).
- Einschätzung: TinyGPT zeigt das Problem generativer Modelle auf Mikrocontrollern (Latenz, Qualität). Ein Lexikon + Faktentabelle antwortet in Millisekunden und sagt ehrlich „Das weiß ich nicht“. Das ist der stärkste Vergleichspunkt der Prior Art.
- Einschätzung: Maker-Projekte zeigen, dass Leute ESP8266 im Mobilitätskontext bauen, aber fast nur als Anzeige von Live-Daten. Ein Frage-Antwort-Gerät ohne Netz ist dort neu (keine Gegenbeispiele gefunden).

### Gaps
- Keine Belege für einen tatsächlich gescheiterten Offline-Mobilitätsassistenten gefunden; was nicht funktioniert hat, lässt sich nur indirekt sagen (Pico-Latenz bei TinyGPT; BVG: sprechende Haltestelle allein schnitt schlechter ab als Fahrzeug + App).
- Keine ESP8266/ESP32-Projekte gefunden, die Verkehrsregeln oder Führerscheinwissen offline per Fragen beantworten.
- Ob Hybrid-Systeme (Offline-Fallback) in Serienfahrzeugen von Nutzern tatsächlich genutzt werden: keine Nutzungsdaten gefunden.

## Wo bringt „offline, winzig, billig“ echten Mehrwert, wo ist es sinnlos? Welche Demo überzeugt Fachleute?

### Takeaway
Funklöcher sind in Deutschland flächenmäßig klein geworden (2,1 % weiße Flecken), deshalb trägt das Argument „Funkloch“ allein nicht. Tragfähiger sind: deterministische, prüfbare Antworten ohne Halluzination, Datenschutz (keine Frage verlässt das Gerät), Kosten und Energie (Gerät für wenige Euro, Batterie), Robustheit an festen Orten (Tiefgarage, Tunnel, Verleihstation, Werkstatt). Wo ein Smartphone mit Live-Daten verfügbar ist (Fahrplan, Preise, E-Auto-Modelle), ist das Gerät unterlegen.

### Cited Findings
- Laut Bundesnetzagentur waren ~95 % der Fläche mit 5G versorgt (Okt. 2025); weiße Flecken (kein 4G/5G) 2,10 % der Fläche; graue Flecken (nur bei einzelnen Anbietern) knapp 14 % — [BNetzA PM 15.12.2025](https://www.bundesnetzagentur.de/SharedDocs/Pressemitteilungen/DE/2025/20251215_5G.html), [BNetzA Mobilfunk-Monitoring](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/Breitband/Mobilfunk-Monitoring/artikel.html?nn=864354)
- Mobilfunkmesswoche Mai 2025: ~98 % der Messpunkte im 4G/5G-Netz, regional unterschiedlich — [ZDFheute](https://www.zdfheute.de/politik/deutschland/mobilfunk-netz-abdeckung-funkloecher-messwoche-100.html), [BNetzA erste Ergebnisse](https://www.bundesnetzagentur.de/SharedDocs/Pressemitteilungen/DE/2025/20250606_Messwoche.html)
- Bahntunnel teils noch nicht vollständig versorgt — [t3n](https://t3n.de/news/bahn-tunnel-handy-empfang-zug-1518630/)
- Kein Rechtsanspruch auf flächendeckende Mobilfunkversorgung — [BNetzA Mobilfunkversorgung](https://www.bundesnetzagentur.de/DE/Vportal/TK/InternetTelefon/Mobilfunkversorgung/start.html)
- Offline-Begründung der Industrie: Tunnel, Parkhäuser, ländliche Gebiete — [Amazon Developer Blog](https://developer.amazon.com/en-US/blogs/alexa/alexa-auto/2019/09/enabling-offline-access-to-alexa-in-vehicles-with-local-voice-control-extension-to-alexa-auto-sdk-v2-0)
- Offline-Fahrplan im Flash, weil sich der Fahrplan nur jährlich ändert — [Hackster Tram Board](https://www.hackster.io/supertoub/tram-departure-board-1fcd47) (via Suchzusammenfassung)

### Inferences
- Einschätzung, Mehrwert echt: (a) Fahrzeug-Handbuchwissen (Warnleuchten) im Fahrzeug oder Mietwagen; (b) feste Infopunkte ohne Netzanbindung und ohne Wartungsvertrag: Verleihstation für Pedelecs/E-Scooter, Fahrradladen, Fahrschule, Wohnmobil-Vermietung; (c) Bildung/Schule: Verkehrserziehung mit einem Gerät ohne Internet, ohne Konto, ohne Tracking; (d) Lehrstück „erklärbare KI“: jede Antwort auf eine Tabellenzeile mit Quelle zurückführbar.
- Einschätzung, sinnlos: Fahrplanauskunft, Verspätung, Ladesäulenverfügbarkeit, Preise, Routen — alles Live-Daten oder Rechnen; das kann UltraTiny per Design nicht, und das Handy kann es besser.
- Einschätzung, ehrliche Grenze für die Demo: Regelwissen ändert sich (eKFV 01.03.2027). Das Gerät muss neu kompiliert werden. Das als Stärke zeigen: versionierte Faktentabelle mit Stand-Datum und Quelle pro Tripel.
- Einschätzung, überzeugendste Demo für ein Mobilitätsfachpublikum: **„Wer darf was womit?“** — Kleinfahrzeuge (Pedelec, S-Pedelec, E-Scooter, Mofa, Lastenrad) plus Führerscheinklassen und Tempolimits. Gründe: (1) aktueller Anlass (eKFV-Novelle, Inkrafttreten 01.03.2027); (2) häufige Verwechslungen in der Öffentlichkeit (Pedelec vs. S-Pedelec; selbst eine Fachzeitschrift lag falsch, siehe PC-Welt-Widerspruch oben) — daran zeigt sich der Wert verlässlicher Fakten; (3) kompakt (< 300 Tripel), passt ins Budget; (4) der Experte kann jede Antwort fachlich verantworten; (5) Synonym- und Tippfehlerverarbeitung lässt sich live zeigen („E-Roller“, „Speedpedelec“, „S Pedelek“).
- Einschätzung, zweite Wahl: EU-Fahrzeugklassen + Ladestecker als „Fachjargon-Übersetzer“ für Flotten- und Ladeinfrastruktur-Leute.

### Gaps
- Keine Studie gefunden, die Nutzerbedarf an Offline-Regelauskunft (z. B. an Verleihstationen) quantifiziert.
- Keine Daten zur Funkversorgung in Tiefgaragen/Parkhäusern gefunden.
