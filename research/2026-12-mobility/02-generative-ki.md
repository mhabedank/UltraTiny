<!-- Deep-Research-Lauf vom 8. Dezember 2026 (zweite Runde, auf Wunsch des Inhabers breiter: generative KI allgemein, mehrere Vorschläge). Drei Recherche-Agenten (Sensordaten, GenAI-Fähigkeiten, Mobility-Szenarien), ein Bericht-Agent; Notizen unter notes/genai/. Nicht gegengeprüft. -->

# Ein winziges Modell komprimiert, warnt und erklärt

Ein Sprachmodell mit 0,6M Parametern auf dem ESP8266 taugt nicht als Chatbot. Es taugt aber als **Vorhersage-Maschine für Mobilitätsdaten**, und daraus lassen sich mindestens sieben verschiedene Proofs of Concept bauen. Das Modell sagt das nächste Token voraus. Ein Token kann ein Buchstabe sein, aber auch eine Geschwindigkeitsklasse, eine Haltestelle, eine Gitterzelle oder eine CAN-ID. Mit derselben Fähigkeit kann es fünf Dinge: Daten **verlustfrei komprimieren**, **Überraschung als Alarm** melden, **neue Fahrten erzeugen**, den **nächsten Halt vorhersagen** und **Codes in Text** oder Text in Codes übersetzen. Die Literatur behandelt Mobilitätsdaten längst als Token-Folgen (CAN-BERT, TrajGPT, MobilityGPT). Eine Umsetzung auf einem Mikrocontroller für wenige Euro habe ich aber nicht gefunden. Das ist die Lücke für LinkedIn. Am besten zur heutigen Hardware passen Aufgaben mit wenigen Token pro Sekunde, zum Beispiel 1-Hz-Telemetrie. Echtzeit auf dem CAN-Bus ist dagegen bei etwa 5 Token/s unrealistisch. Meine Favoriten sind der Funk-Kompressor für LoRa-Tracker, der Überraschungs-Alarm und die Ladesäule, die ihren Fehler erklärt. Die Wahl bleibt beim Projektinhaber.

**Zum Lesen.** Aussagen mit Quelle sind **belegt**. Aussagen mit „(Einschätzung)“ sind mein Urteil oder eigene Rechnung. Die Hardware-Eckdaten (ESP8266, ca. 35 KB RAM, keine FPU, ca. 5 Token/s bei 0,6M Parametern int8) stammen vom Projekt selbst und sind hier nicht neu gemessen.

**Grenzen der Quellen.** arxiv.org, usenix.org, hackaday.com, huggingface.co und learn.arm.com waren in der Recherche gesperrt. Angaben zu arXiv-Papern, zur USENIX-Arbeit, zu Hugging-Face-Modellen und zu Hackaday-Artikeln stammen daher aus Such-Auszügen oder Sekundärquellen, nicht aus dem Volltext. Vor einer Veröffentlichung sollten die Zahlen am Original geprüft werden. Lizenzen sind nur notiert, nicht juristisch bewertet.

## Was auf den Chip passt: Sequenzen mit wenigen Token pro Sekunde

**Belegt.** Öffentliche Sprachmodelle auf Mikrocontrollern laufen fast alle auf dem ESP32-S3 mit PSRAM. Ein 260K-Modell (TinyStories) braucht dort etwa 1 MB und schafft rund 19 bis 33 Token/s ([jstephencorey/esp32-llm](https://github.com/jstephencorey/esp32-llm), [doryiii/esp32-llm](https://github.com/doryiii/esp32-llm)). Ein 28,9M-Modell läuft mit 4 Bit und knapp 10 Token/s. Der Trick: 25M Parameter liegen als Tabelle im Flash, und pro Token werden nur etwa 450 Byte gelesen ([slvDev/esp32-ai](https://raw.githubusercontent.com/slvDev/esp32-ai/main/README.md), [CNX Software](https://www.cnx-software.com/2026/08/03/28-9m-parameter-llm-runs-locally-on-esp32-s3-at-9-tokens-s/?amp=1&noamp=mobile)). Einen llama2.c-Port für den ESP8266 fand die Recherche nicht. Generierung jenseits von Text gibt es auch: Ein Welt-Modell mit 26K bis 131K Parametern „träumt“ auf dem RP2350 Spielszenen ([Electronicsforu](https://www.electronicsforu.com/news/tiny-ais-dream-up-games-for-raspberry-pi-pico-to-play)). Bild-Diffusion und neurale Sprachausgabe brauchen dagegen den ESP32-S3 oder RP2350. sanoTTS (567K Parameter) spricht auf dem S3 schneller als Echtzeit, auf dem ESP32-C3 ohne FPU aber fast sechsmal langsamer als Echtzeit ([arXiv 2608.21378](https://arxiv.org/pdf/2608.21378)).

**Einschätzung.** Bei 5 Token/s gilt eine einfache Faustregel. Alles, was mit einem Wert pro Sekunde oder langsamer anfällt, ist machbar: GPS-Fix, Geschwindigkeit, Akkuspannung, Haltestellenfolge. Alles mit 50 bis 100 Hz (IMU, Vibration) braucht Vorverarbeitung zu Merkmal-Token oder den ESP32-S3. Text entsteht mit etwa einem Satz in sechs Sekunden. Das reicht für einen Bericht am Ende einer Fahrt, nicht für Dialog. UltraTiny wäre nach dem Rechercheergebnis das erste dokumentierte Sprachmodell auf einem ESP8266. Das ist schon für sich ein Aufhänger.

## Sieben Vorschläge, geordnet nach dem, was das Modell tut

### Vorschlag 1 – Kompression durch Vorhersage: der Funk-Kompressor für LoRa-Tracker

**Szene und Gerät.** Ein Tracker an einem Lastenrad, einer Palette oder einem Paket sendet per LoRaWAN. Auf dem Board läuft das Modell als Encoder, im Backend dasselbe Modell als Decoder.

**Was das Modell tut.** Es sagt die nächste Position voraus (Gitterzelle oder Delta plus Zeitklasse). Ein arithmetischer Kodierer schreibt nur so viele Bits, wie die Wahrheit vom Modell abweicht. Gute Vorhersage heißt wenige Bits. Das ist verlustfrei.

**Warum offline und billig.** **Belegt:** Eine LoRaWAN-Nachricht trägt im EU868-Band bei langsamen Datenraten höchstens **51 Byte** Nutzdaten ([RAKwireless](https://docs.rakwireless.com/product-categories/software-apis-and-libraries/rui3/appendix)). Das Community-Netz TTN erlaubt **30 Sekunden Sendezeit pro Gerät und Tag** ([TTN](https://www.thethingsnetwork.org/docs/lorawan/duty-cycle/index.html)). Ein Tracker hält bei einer Position pro Tag bis zu **10 Jahre**, bei einer pro Stunde nur etwa **2 Jahre** ([Nordic Semiconductor](https://www.nordicsemi.com/Nordic-news/2021/06/Digital-Matters-Yabby-Edge-Cellular-uses-Nordic?lang=en)). Die Theorie ist klar: Arithmetische Kodierung ist optimal, die Kompression hängt nur vom Wahrscheinlichkeitsmodell ab ([Delétang et al., ICLR 2024](https://arxiv.org/abs/2309.10668)). Für GPS gibt es Vorhersage plus arithmetische Kodierung bisher nur mit festen Bewegungsmodellen ([Koegel & Mauve](https://publications.cs.hhu.de/library/Koegel2011c.pdf)). Neuronale Kompression auf LoRa-Geräten war bisher verlustbehaftet ([HAL hal-03312481](https://hal.archives-ouvertes.fr/hal-03312481), [EdgeCodec](https://arxiv.org/html/2507.06040v1)). **Einschätzung:** Ein verlustfreier neuronaler Kompressor auf einem Mikrocontroller wäre damit neu. Rechenbeispiel ohne Messung: Ein 51-Byte-Paket hat 408 Bit. Braucht das Modell im Schnitt 2 Bit pro Fix, passen rund 200 Fixes in ein Paket.

**Trainingsdaten.** comma2k19 mit GNSS, CAN und IMU unter **MIT** ([GitHub](https://github.com/commaai/comma2k19)). GeoLife-Trajektorien nur **nicht-kommerziell** ([Microsoft User Guide](https://microsoft.com/en-us/research/wp-content/uploads/2016/02/User20Guide-1.2.pdf)). Am glaubwürdigsten sind eigene Fahrten auf der Demo-Route.

**ESP8266 oder ESP32-S3.** Passt auf den ESP8266 (Einschätzung). Ein Tracker sendet selten, und ein Fix pro Sekunde mit zwei bis drei Token liegt unter 5 Token/s.

**Erfolg messen.** Bits pro Fix und Bytes pro Fahrtminute. Vergleich mit Rohdaten, Bit-Packing und klassischen MCU-Kompressoren wie LZ4 und Heatshrink, die auf STM32 bereits vermessen sind ([Frontiers 2026](https://www.frontiersin.org/journals/computer-science/articles/10.3389/fcomp.2026.1925314/full)). Prüfung: Der Decoder am PC rekonstruiert jede Fahrt bitgenau.

**Demo-Satz.** „Eine Stunde Lastenrad-Route in einem einzigen 51-Byte-LoRa-Paket – weil der Chip schon ahnt, wohin es geht.“

**Hauptrisiko.** Bitgenauigkeit. Weichen Board und PC in einer einzigen Wahrscheinlichkeit ab, ist der Rest der Nachricht Müll. Fließkomma-Unterschiede können das Dekodieren brechen ([arXiv 2601.02875](https://arxiv.org/pdf/2601.02875)). Zweites Risiko: Auf fremden Routen sinkt die Kompression stark.

**Varianten.** Dasselbe Prinzip passt auf Parksensoren („sende nur, wenn Dienstag 8 Uhr anders ist als sonst“), auf Scooter-Telemetrie und auf Ladesitzungs-Logs (OCPP) im Backend (Einschätzung). Der Bosch-Parksensor etwa ist auf **5 Jahre** mit fest verbauter Batterie ausgelegt ([LoRa Alliance Datenblatt](https://lora-alliance.org/wp-content/uploads/2019/07/parking-lot-sensor-datasheet.pdf)).

### Vorschlag 2 – Überraschung als Alarm: Akku, Scooter, Schiene, CAN-Log

**Szene und Gerät.** Ein Knoten liest einen ruhigen Datenstrom mit. Vier Varianten bieten sich an: E-Bike-Akku (Spannung, Strom, Temperatur), E-Scooter (Bewegungsereignisse), Drehgestell eines Zuges (Vibrationsmerkmale) oder ein CAN-Log aus einem Fahrzeug.

**Was das Modell tut.** Es lernt nur „normale Fahrt“. Für jedes neue Token berechnet es, wie überrascht es ist (negative Log-Likelihood). Eine Überraschungskurve auf dem Display steigt, wenn etwas nicht passt. Fehlerbeispiele zum Trainieren braucht es nicht.

**Warum offline und billig.** **Belegt:** Für CAN ist „Sprachmodell über CAN-IDs plus Schwelle“ Stand der Technik. CAN-BERT erreicht auf dem Car-Hacking-Datensatz F1-Werte von 0,81 bis 0,99 ([arXiv 2210.09439](https://ar5iv.labs.arxiv.org/html/2210.09439)). Für Stürze mit Rad und Scooter fehlen echte Unfalldaten, sie werden simuliert ([TU Delft](https://repository.tudelft.nl/file/File_9aa5f68b-ed42-4b59-abc1-dd9b970ef66e?preview=1)). Für E-Bike-Akkus gibt es unüberwachte Anomalieerkennung mit CNN-LSTM, also ohne gelabelte Fehler ([MDPI Batteries](https://www.mdpi.com/2313-0105/11/10/384)). Ein LSTM zur Akku-Zustandsschätzung lief bereits auf einem ESP32 ([PoliMi/Infineon](https://re.public.polimi.it/retrieve/38c4f93b-4c1b-4283-93bd-a2748277047d/1-s2.0-S2352152X26003373-main.pdf)). Siemens erkennt am RRX Anomalien über Beschleunigungssensoren an Rädern und Drehgestellen ([Siemens](https://www.siemens.com/global/en/company/stories/digital-transformation/rrx-ai.html)). **Einschätzung:** Ein Modell, das nur Normalfahrt kennt, umgeht das Labelproblem. Ein GPT-artiges Next-Token-Modell auf einem Mikrocontroller fand die Recherche für keine dieser Varianten.

**Trainingsdaten.** CAN: HCRL Car-Hacking, **für akademische Zwecke freigegeben**, Zitation erbeten, keine formale Lizenz ([HCRL](https://sites.google.com/hksecurity.net/hcrl/Datasets/car-hacking-dataset)); comma2k19 (**MIT**) für Normalfahrt. Scooter: E-Scooter-Sturzdaten, als öffentlich angegeben, Lizenz nicht geprüft ([techscience.com](https://techscience.com/cmc/v71n2/45829/html)). Straße: Vibrationsdatensatz aus einem IoT-Schlagloch-Projekt, veröffentlicht, Lizenz nicht geprüft ([ia.spcras.ru](https://ia.spcras.ru/index.php/sp/article/download/17510/15586)). Akku und Schiene: Keine offenen Daten mit belegter Lizenz gefunden; eigene Messungen sind der sichere Weg.

**ESP8266 oder ESP32-S3.** Akku mit 1 Hz und CAN-Log-Replay passen auf den ESP8266 (Einschätzung). Scooter-IMU und Schienen-Vibration (50 bis 100 Hz und mehr) brauchen Merkmal-Token oder den ESP32-S3.

**Erfolg messen.** Trefferquote und Fehlalarme pro Stunde, Vergleich mit einer einfachen Schwelle. Bei CAN: F1 auf HCRL-Angriffen, direkt vergleichbar mit CAN-BERT.

**Demo-Satz.** „Der Chip weiß, wie sich eine normale Fahrt anfühlt – und schlägt Alarm, wenn die Daten keinen Sinn mehr ergeben.“

**Hauptrisiko.** Bei CAN die Geschwindigkeit. **Belegt:** Bei 1 Mbit/s bleiben pro Frame etwa **37 µs** ([arXiv 2505.14924](https://arxiv.org/pdf/2505.14924)). **Einschätzung:** 5 Token/s sind 200 ms pro Token, also rund fünftausendmal zu langsam. Die CAN-Variante muss offen als Log-Scoring oder verlangsamtes Replay laufen. Sonst kostet sie Glaubwürdigkeit beim Fachpublikum. Bei Akku und Schiene ist das Risiko die Datenbeschaffung.

### Vorschlag 3 – Generator: Fahrprofile und synthetische Fahrten auf Knopfdruck

**Szene und Gerät.** Ein Board mit kleinem Display. Ein Knopf wählt „Stadtbus“, „Überland“ oder „Berufsverkehr“. Das Modell zeichnet ein neues Geschwindigkeitsprofil Sekunde für Sekunde. Variante: Ein Leihrad lädt nie echte Fahrten hoch, nur statistisch ähnliche, erzeugte.

**Was das Modell tut.** Es sampelt eine Folge von Geschwindigkeitsklassen (z. B. 1 km/h pro Klasse) oder Haltestellen. Ein Start-Token steuert den Typ.

**Warum offline und billig.** **Belegt:** Fahrzyklen werden mit GANs, Normalizing Flows, Transformern und Diffusion erzeugt, alles auf GPU oder PC ([Behnia et al.](https://ar5iv.labs.arxiv.org/html/2112.08361), [arXiv 2602.05028](https://arxiv.org/html/2602.05028)). Markov-Ketten sind die klassische Baseline, können aber nicht konditioniert werden ([Behnia et al.](https://ar5iv.labs.arxiv.org/html/2112.08361)). Bei Trajektorien im Kreisverkehr trainierte ein autoregressiver Transformer stabiler als ein GAN ([PoliTo](https://webthesis.biblio.polito.it/40495/1/tesi.pdf)). MobilityGPT erzeugt synthetische Trajektorien autoregressiv ([arXiv 2402.03264](https://arxiv.org/html/2402.03264v3)). **Einschätzung:** Das Datenschutz-Argument trägt: Rohdaten verlassen das Fahrzeug nie.

**Trainingsdaten.** comma2k19 (**MIT**) für Geschwindigkeit; Citi-Bike-Fahrten unter einer eigenen Lizenz, die Nutzung „for any lawful purpose“ erlaubt ([Citi Bike Data License](https://ride.citibikenyc.com/data-sharing-policy)); GeoLife nur **nicht-kommerziell**.

**ESP8266 oder ESP32-S3.** Passt auf den ESP8266 (Einschätzung). Ein 60-Sekunden-Zyklus entsteht in etwa 12 Sekunden, mit 5-Sekunden-Token schneller.

**Erfolg messen.** Statistik der erzeugten gegen echte Zyklen: Verteilung der Beschleunigung, Stillstandsanteil, v·a. Das ist in der Fahrzyklus-Literatur üblich. Ein GAN-Ansatz nennt unter 10 % relative Abweichung als Ziel ([research.tec.mx](https://research.tec.mx/vivo-tec/display/AcademicArticleSCO_85179122772)).

**Demo-Satz.** „Dieser Chip träumt Stadtbus-Fahrten, die es nie gab – statistisch nicht von echten zu unterscheiden.“

**Hauptrisiko.** Profis sehen Generierung allein schnell als Spielerei (Einschätzung). Der Nutzen muss klar benannt sein: Testdaten, Datenschutz, Prüfstand-Zyklen.

### Vorschlag 4 – Vorhersage: nächster Halt, nächste Station, nächste Abbiegung

**Szene und Gerät.** Ein Fahrradcomputer ohne Karte sagt die nächste Abbiegung voraus. Oder eine Leihrad-Station sagt voraus, wohin Räder als Nächstes fahren. Oder ein Bus-Knoten ahnt den nächsten Halt und die Haltezeit.

**Was das Modell tut.** Next-Token-Vorhersage über Haltestellen-IDs, Stations-IDs oder Gitterzellen statt über Buchstaben. Ausgabe: die drei wahrscheinlichsten Ziele mit Wahrscheinlichkeit.

**Warum offline und billig.** **Belegt:** Kleine Modelle für den nächsten Ort mit Embedding, RNN und Softmax zielen ausdrücklich auf Edge-Geräte, berichten aber kein Mikrocontroller-Deployment ([arXiv 2402.00306](https://arxiv.org/abs/2402.00306v1)). Ein Encoder-Transformer für Zeitreihen lief 8-bit-quantisiert auf einem ESP32 ([zitiert in arXiv 2505.17662](https://arxiv.org/html/2505.17662v1)). **Einschätzung:** Das ist strukturell genau UltraTinys Zeichen-Modell mit anderem Vokabular. Einige hundert Haltestellen passen leicht ins RAM-Budget.

**Trainingsdaten.** Citi Bike (Stationsfolgen, eigene freie Lizenz, s. o.); DELFI-GTFS-Fahrpläne unter **CC BY 4.0** mit Pflichtvermerk ([Transitland](https://www.transit.land/feeds/f-delfi~de)); eigene Routen für den Fahrradcomputer.

**ESP8266 oder ESP32-S3.** Passt auf den ESP8266 (Einschätzung). Eine Vorhersage pro Halt oder Kreuzung ist weit unter 5 Token/s.

**Erfolg messen.** Top-1- und Top-3-Treffer gegen Baselines: „häufigster Nachfolger“ und Markov-Kette. Die Recherche fand dazu keine verifizierten Vergleichszahlen von Mikrocontrollern.

**Demo-Satz.** „Mein Fahrradcomputer beendet meinen Satz: Er weiß, wo ich abbiege – ohne Karte und ohne Cloud.“

**Hauptrisiko.** Leicht verständlich, aber wenig neu. Fachleute fragen: „Kann das nicht auch eine Tabelle?“ Das Modell muss die Markov-Baseline sichtbar schlagen (Einschätzung).

### Vorschlag 5 – Code wird Klartext: die Ladesäule erklärt ihren Fehler

**Szene und Gerät.** Eine AC-Ladesäule oder Wallbox mit kleinem Display. Variante ÖPNV: ein Info-Knoten im Fahrzeug macht aus Störungscode 47 einen Fahrgasttext, auch im Tunnel.

**Was das Modell tut.** Es liest die Ereignisfolge (OCPP-Meldungen, Fehlercodes) und schreibt einen kurzen deutschen Satz: „Karte erkannt, Fahrzeug hat bei 80 % gestoppt – wahrscheinlich Grenze im Fahrzeug.“ Zahlen und Namen kommen aus einer Tabelle, das Modell formuliert nur.

**Warum offline und billig.** **Belegt:** Laut P3 gelingen inzwischen **86 %** der CCS-Ladevorgänge, also scheitert noch etwa **jeder siebte** ([P3](https://p3-group.com/Insights/charging-success-rate/)). Die Messsignale sind auf Fahrzeug, Säule, Backend und Bezahlterminal verteilt ([electrive](https://www.electrive.com/2026/03/25/charging-success-rate-a-new-metric-to-make-ev-charging-more-reliable/)). Neun von zehn Fahrern hatten schon Ladefehler ([elektroauto-news](https://www.elektroauto-news.net/news/laden-in-deutschland-jeder-fuenfte-vorgang-scheitert)). Im November 2026 bildete sich in Deutschland ein breites Bündnis für bessere Ladequalität ([electrive](https://electrive.com/2026/11/29/broad-alliance-aims-to-improve-charging-quality-for-evs-in-germany)). Data-to-Text-Modelle erreichen teils nur etwa **20 % faktische Korrektheit** ([LREC 2022](https://aclweb.org/anthology/2022.lrec-1.745.pdf)). **Einschätzung:** Deshalb Zahlen nie vom Modell erfinden lassen, sondern als Platzhalter aus der Tabelle füllen.

**Trainingsdaten.** Ein öffentlicher OCPP-Log-Datensatz mit Ergebnissen wurde nicht gefunden. Wege: eigene Logs einer Wallbox, ein OCPP-Simulator oder handgeschriebene Paare aus Code und Satz (eigene Daten, MIT). Für Fahrgasttexte: alte Störungsmeldungen eines Verkehrsbetriebs, Lizenz im Einzelfall.

**ESP8266 oder ESP32-S3.** Ein Satz auf Deutsch passt auf den ESP8266, etwa 6 Sekunden für 30 Zeichen (Einschätzung). Mehrsprachig wird eng, weil im Flash nur ein Modell dieser Größe Platz hat. Sprachausgabe braucht den ESP32-S3; ein deutsches Offline-TTS für den ESP32 ist nicht belegt.

**Erfolg messen.** Anteil richtiger Diagnosen auf einem Testset von Fehlerfällen; Faktentreue (jede Zahl stimmt mit dem Log überein); Lesbarkeit im Urteil von Laien.

**Demo-Satz.** „Die Ladesäule erklärt ihren Fehler in einfachem Deutsch – offline, bevor du die Hotline anrufst.“

**Hauptrisiko.** Datenmangel und Textqualität. Ein 0,6M-Modell schreibt keine freien Sätze in Produktqualität (Einschätzung). Ohne echte Logs wirkt die Demo gestellt.

### Vorschlag 6 – Text wird Befehl: Freitext in ein LoRa-Paket

**Szene und Gerät.** Ein Fahrer oder Streckenläufer tippt auf einer kleinen Tastatur „Tank leer A7 km 120“. Das Gerät macht daraus einen Bericht mit Code, Ort und Dringlichkeit, der in ein einziges LoRa-Paket passt. Variante: „Wie komme ich zum Hbf?“ wird zu `R(HBF,ab=jetzt)` und dann zur Abfrage eines Fahrplans im Flash.

**Was das Modell tut.** Es übersetzt natürliche Sprache in eine kleine, feste Befehlssprache. Eine Grammatik-Maske lässt bei jedem Schritt nur gültige Zeichen zu. Die Ausgabe ist damit immer parsebar.

**Warum offline und billig.** **Belegt:** Grammatik-beschränktes Dekodieren macht kleine Modelle bei Tool-Calls und JSON zuverlässig; die kleinsten belegten Modelle haben aber 0,5B Parameter ([IJCAI 2026](https://www.ijcai.org/proceedings/2026/0267.pdf)). Bei Bash-Befehlen stieg die Erfolgsquote kleiner Modelle mit Grammatik von 62,5 % auf 75,2 % ([NVIDIA](https://developer.nvidia.com/blog/improving-bash-generation-in-small-language-models-with-grammar-constrained-decoding/)). Das 51-Byte-Limit von LoRaWAN gilt wie in Vorschlag 1. **Einschätzung:** Für eine Mini-Sprache mit festem Vokabular ist die Grammatik ein winziger Automat. Er kostet pro Schritt nur wenige Vergleiche und passt in 35 KB RAM. Auf Mikrocontrollern fand die Recherche keine solche Demo.

**Trainingsdaten.** Eigene Paare aus Freitext und Code (MIT), erweitert um Tippfehler und Synonyme. Fahrpläne: DELFI-GTFS (**CC BY 4.0**).

**ESP8266 oder ESP32-S3.** Text-Eingabe passt auf den ESP8266 (Einschätzung). Sprach-Eingabe braucht den ESP32-S3: ESP-SR erkennt bis zu 200 Befehle offline, aber nur Chinesisch und Englisch ([Espressif](https://docs.espressif.com/projects/esp-sr/en/latest/esp32s3/speech_command_recognition/README.html)).

**Erfolg messen.** Anteil exakt richtiger Befehle auf einem Testset; Bytes pro Bericht gegen Freitext; Robustheit gegen Tippfehler.

**Demo-Satz.** „Der Fahrer tippt einen Satz, der Chip macht daraus einen 20-Byte-Störungsbericht, der per LoRa rausgeht.“

**Hauptrisiko.** Fachleute fragen, ob ein Formular nicht reicht. Der Mehrwert zeigt sich erst bei freier, fehlerhafter Eingabe (Einschätzung).

### Vorschlag 7 – Regelwissen-Auskunft: „Wer darf was womit wie schnell?“

**Szene und Gerät.** Ein Gerät in Verleihstation, Radladen oder Fahrschule beantwortet Fragen wie „Braucht ein S-Pedelec einen Helm?“. Grundlage ist eine kompilierte Faktentabelle, das Modell versteht die Frage und formuliert.

**Was das Modell tut.** Frage verstehen, Fakt nachschlagen, Antwort schreiben. Kein Fakt wird erfunden; fehlt er, sagt das Gerät „Das weiß ich nicht“.

**Warum offline und billig.** **Belegt:** Gesetze und Verordnungen sind nach **§ 5 Abs. 1 UrhG gemeinfrei** ([gesetze-im-internet.de](https://www.gesetze-im-internet.de/urhg/__5.html)). Ein S-Pedelec ist ein Kleinkraftrad mit Helmpflicht und Versicherungskennzeichen ([Stadt Tübingen](https://www.tuebingen.de/radfahren/34044/43211.html)). Die eKFV-Novelle gilt in Teilen ab **01.03.2027** ([BMV](https://www.bmv.de/SharedDocs/DE/Artikel/StV/Strassenverkehr/elektrokleinstfahrzeuge-verordnung-faq-novelle.html)). Ein Handbuch-Assistent „TinyGPT at the Edge“ braucht auf dem Pico über 200 Sekunden pro Antwort ([Projektseite](https://science.ecosyste.ms/projects/190629)). **Einschätzung:** Das Paket aus Kleinfahrzeugen, Führerscheinklassen und Tempolimits hat unter 300 Fakten und passt in etwa 2 KB.

**Trainingsdaten.** StVO, FeV, eKFV (gemeinfrei); Wikidata (**CC0**); eigene Fakten (MIT).

**ESP8266 oder ESP32-S3.** Passt heute auf den ESP8266.

**Erfolg messen.** Anteil richtiger Antworten auf einem Fragenkatalog mit Synonymen und Tippfehlern; Anteil ehrlicher „weiß ich nicht“ bei Fragen außerhalb der Tabelle.

**Demo-Satz.** „Selbst Fachmedien verwechseln Pedelec und S-Pedelec. Dieser Chip nicht – und er nennt Stand und Paragraf.“

**Hauptrisiko.** Wenig „generativ“ im Sinne dieses Berichts, und Regeln ändern sich. Gegenüber dem Handy fehlt der Live-Nutzen (Einschätzung).

### Am Rand: Mini-Verkehrssimulator als Welt-Modell

**Einschätzung.** TinyWorldformer zeigt, dass ein Welt-Modell mit bis zu 131K Parametern auf dem RP2350 den nächsten Zustand vorhersagt ([AI Weekly](https://aiweekly.co/alerts/tinyworldformer-runs-world-model-and-actor-on-pi-pico-2-w)). Übertragen hieße das: Der Chip „träumt“ die Belegung einer Kreuzung oder eines Ladeparks. Das ist reizvoll, aber zu wenig an echten Mobilitätsdaten verankert für einen ersten PoC. Gleiches gilt für Bild-Diffusion (Haltestellen-Icons), die den ESP32-S3 oder RP2350 braucht.

## Vergleich: Kompression und Überraschung führen bei Neuheit und Messbarkeit

Die Tabelle ist durchgehend **Einschätzung**. Sie fasst die Belege oben zusammen. „Hoch“ ist jeweils gut für das Projekt, außer beim Aufwand.

| # | Vorschlag | Neuheit / Prior Art | Messbarkeit | Passung ESP8266 heute | Wow für Fachpublikum | Aufwand |
|---|---|---|---|---|---|---|
| 1 | Funk-Kompressor (LoRa) | **Hoch**: verlustfrei neuronal auf MCU nicht gefunden | **Hoch**: Bits pro Fix, bitgenaue Rückgewinnung | **Hoch** | Hoch bei IoT- und Flottenleuten | Mittel bis hoch (arithmetischer Kodierer, Bitgenauigkeit) |
| 2 | Überraschungs-Alarm | Mittel: CAN-BERT ist Vorbild, MCU-Version neu | **Hoch**: F1, Fehlalarme | Hoch (Akku, CAN-Replay), mittel (IMU, Vibration) | **Hoch**: Kurve springt live | Mittel |
| 3 | Fahrprofil-Generator | Mittel: viel Forschung, nichts auf MCU | Mittel: Verteilungsvergleich | **Hoch** | Mittel; Gefahr „Spielerei“ | **Niedrig** |
| 4 | Nächster Halt / Abbiegung | Niedrig bis mittel | **Hoch**: Top-k-Treffer | **Hoch** | Mittel; leicht verständlich | **Niedrig** |
| 5 | Ladesäule erklärt sich | Mittel: Fahr-Feedback-NLG gibt es, nicht auf MCU | Mittel: Diagnose- und Faktentreue | Mittel (ein Satz Deutsch ja, mehrsprachig eng) | **Sehr hoch**: aktuelles Ärgernis | Hoch (Daten fehlen) |
| 6 | Freitext → LoRa-Befehl | Mittel: Grammatik-Dekodieren erst ab 0,5B belegt | **Hoch**: exakte Treffer | **Hoch** | Mittel | Mittel |
| 7 | Regelwissen-Auskunft | Mittel: in Mobilität keine Gegenbeispiele | **Hoch** | **Hoch** | Mittel | **Niedrig** (Vorarbeit liegt vor) |

**Einschätzung.** Die Tabelle zeigt ein Muster. Vorschläge, die das Modell als **Wahrscheinlichkeitsmaschine** nutzen (1, 2, 4), sind messbar und passen zur Hardware. Vorschläge, die **flüssigen Text** brauchen (5, teils 6 und 7), haben den größten Wow-Effekt, tragen aber das höchste Qualitätsrisiko. Ein kluger PoC verbindet beide Seiten: Zahlen aus der Wahrscheinlichkeit, ein kurzer Satz als Abschluss.

## Was das für UltraTiny selbst bedeutet

**Bitgenauigkeit wird zur Bedingung.** Verlustfreie Kompression (Vorschlag 1) funktioniert nur, wenn Board und PC exakt dieselben ganzzahligen Wahrscheinlichkeiten berechnen. Fließkomma-Abweichungen können das Dekodieren brechen ([arXiv 2601.02875](https://arxiv.org/pdf/2601.02875)). **Einschätzung:** Das berührt die Parität PC/Board (Constitution III). Nach den Projektregeln wäre es damit ein Feature mit eigener Spec, kein Bugfix. Dasselbe gilt, falls neue Token-Vokabulare (Haltestellen, Geschwindigkeitsklassen, CAN-IDs) das UTNY- oder UTKI-Format ändern müssten. Das habe ich nicht am Code geprüft.

**Spec 013 ist schon Kompressionstechnik.** **Einschätzung:** Der geplante Pfad „Hash-n-Gramme im Flash plus Mixer“ ist im Kern Context Mixing, also die Technik klassischer Spitzen-Kompressoren. Roadmap und Telemetrie-Kompression sind damit dieselbe Arbeit. Für periodische Ströme wie CAN-IDs sind n-Gramme vermutlich schon allein stark. Ein Vergleich „n-Gramm gegen RNN gegen Transformer auf demselben Board“ wäre selbst ein guter LinkedIn-Beitrag. Ob der n-Gramm-Pfad deutlich mehr als 5 Token/s schafft, ist ungemessen.

**CAN in Echtzeit ist kein Ziel.** **Belegt:** Ein Inline-IDS hat bei 1 Mbit/s etwa 37 µs pro Frame ([arXiv 2505.14924](https://arxiv.org/pdf/2505.14924)). **Einschätzung:** Mit 200 ms pro Token fehlen rund vier Größenordnungen. Jede CAN-Demo muss als Log-Bewertung oder verlangsamtes Replay deklariert sein. Dazu kommt: Der ESP8266 hat keinen CAN-Controller; der ESP32 hat einen (TWAI), braucht aber einen externen Transceiver ([Espressif](https://docs.espressif.com/projects/esp-idf/en/latest/api-reference/peripherals/twai.html)).

**Rekurrente Kerne passen zu Sensorströmen.** **Einschätzung:** Für endlose Datenströme ist ein Modell mit festem Zustand (RNN-artig) günstiger als ein Transformer mit wachsendem Kontext-Speicher. Das ist eine Annahme, nicht gemessen.

## Fazit

Die Recherche verschiebt die Frage. Nicht „Kann ein billiger Chip Text schreiben?“ ist der Kern, sondern „Was kann man mit einer Wahrscheinlichkeit pro Token anfangen?“. Die Antwort ist überraschend breit: Funk sparen, Fehler finden, Fahrten erzeugen, Ziele ahnen. Für alle diese Aufgaben gibt es Forschung auf großen Rechnern, aber nach dem Rechercheergebnis keine Umsetzung auf einem Chip dieser Klasse. Genau dort liegt die Nische, und sie ist mit Zahlen belegbar statt nur mit Vorführeffekten.

Drei Favoriten, ohne der Entscheidung vorzugreifen. **Erstens der Funk-Kompressor (Vorschlag 1)**: am neuesten, am besten messbar, er spricht die Sprache von Flotten-Budgets und nutzt die Roadmap direkt. **Zweitens der Überraschungs-Alarm (Vorschlag 2)**, am besten mit dem Akku oder einem CAN-Replay: Er läuft auf demselben Modell wie der Kompressor, denn viele Bits bedeuten viel Überraschung. Beides zusammen ergibt die Geschichte „ein Modell, zwei Funktionen“. **Drittens die Ladesäule, die sich erklärt (Vorschlag 5)**: Sie trifft die lauteste deutsche E-Mobilitäts-Debatte, braucht aber eigene Daten und ehrliche Grenzen beim Text. Wer schnell und sicher starten will, nimmt stattdessen den Nächster-Halt-Vorhersager oder die Regelwissen-Auskunft. Offen bleiben die Primärprüfung der gesperrten Quellen, verlässliche Lizenzen für Akku-, Schienen- und OCPP-Daten und jeder Beleg dafür, welcher Vorschlag beim Fachpublikum tatsächlich am besten ankommt.
