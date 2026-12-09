# Generative / probabilistische Sequenzmodelle für Mobilitäts-Sensordaten auf Mikrocontrollern (Stand Dez. 2026)

Methodische Notiz: In dieser Session ließen sich arxiv.org und usenix.org nicht per WebFetch abrufen (Host nicht in der Netzwerk-Allowlist). Alle arXiv-Angaben unten stammen daher aus Snippets/Zusammenfassungen der Websuche, nicht aus dem Volltext. Zahlen sollten vor einer Veröffentlichung am Original geprüft werden. 17 Tool-Aufrufe.

## 1. Next-Step-/Trajektorienvorhersage auf dem Gerät (nächster Ort, nächster Halt, Ankunftszeit, Geschwindigkeitsprofil)

### Takeaway
Es gibt kleine RNN-Modelle für die Vorhersage des nächsten Orts, die ausdrücklich auf Edge-Geräte zielen (Embedding + RNN + Softmax über diskrete Orts-IDs, also genau „Next-Token-Prediction über Orte“). Ich habe aber keine veröffentlichte Arbeit gefunden, die so ein Modell tatsächlich auf einem MCU ausführt und Genauigkeit plus Latenz misst. Das ist eine echte Lücke, die ein UltraTiny-Demo füllen könnte.

### Cited Findings
- Jary & Kahani, „An Accurate and Low-Parameter Machine Learning Architecture for Next Location Prediction“: Embedding-Layer, gestapelte RNN-Layer und Softmax. Eingabe sind nur der aktuelle Ort und die vier vorherigen Orte. Zielplattform sind bescheidene Basisstationen und Edge-Geräte mit wenig Speicher, aber kein MCU-Deployment berichtet — [arXiv 2402.00306](https://arxiv.org/abs/2402.00306v1)
- Federated Next-Location Prediction (arXiv, Okt. 2026): ein einzelner Vanilla-RNN-Layer mit 64 Hidden Units sagt die nächste Gitterzelle vorher. Rahmen ist Federated Learning, nicht MCU-Inferenz — [arXiv 2610.39791](https://arxiv.org/pdf/2610.39791)
- LSTM-Klassifikator über Orts-IDs mit On-Device-Kontextdaten für feingranulare Mobilitätsvorhersage — [arXiv 1901.10167](https://arxiv.org/pdf/1901.10167)
- TinyML-Transformer und Mamba, quantisiert und destilliert, für Indoor-Lokalisierung auf Edge-Wearables (Sci. Reports 2025). Das ist Ortsschätzung, keine Ortsvorhersage, zeigt aber, dass Transformer/SSM unter MCU-Budgets für Positionsaufgaben laufen — [PMC11933347](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11933347/)
- Kompakter Encoder-only-Transformer „T3“ (Becnel et al.) für multivariate Zeitreihenprognose in Echtzeit auf einem ESP32, voll 8-bit-quantisiert mit TensorFlow Lite (zitiert im Related Work) — [arXiv 2505.17662](https://arxiv.org/html/2505.17662v1)
- Tiny Transformer auf STM32H7 (Cortex-M7), STM32L4 (Cortex-M4) und GAP9. Ein Transformer-Block braucht 0,14 ms auf GAP9 (Radar-Gesten, Klassifikation), bei 2× geringerer Latenz als CMSIS-NN/PULP-NN — [arXiv 2404.02945](https://arxiv.org/html/2404.02945v1)
- Hinweis aus SCARE (2025): Die mittlere Latenz allein täuscht, weil die maximale Inferenzlatenz zeitweise sprunghaft steigt — [arXiv 2511.06715](https://arxiv.org/pdf/2511.06715v1)

### Inferences
- „Nächster Halt / nächste Zelle“ ist strukturell identisch mit UltraTinys Zeichen-LM. Das Vokabular sind dann Haltestellen-IDs oder Geohash-Zellen statt Zeichen, und Sampling erzeugt plausible Fahrten. Ein Pendler- oder Linienvokabular von wenigen hundert Token passt problemlos in 35 KB RAM. Die Embedding-Tabelle kann wie die heutigen Gewichte aus dem Flash gemappt werden.
- Geschwindigkeitsprofile (1-Hz-Speed, quantisiert in z. B. 64 bis 256 Bins) lassen sich direkt als Token-Sequenz modellieren. Bei ~5 Token/s ist Echtzeit für 1-Hz-Telemetrie gegeben. Für 50 bis 100-Hz-IMU reicht das nicht ohne Downsampling oder Feature-Token.
- Bei gleicher Aufgabe haben rekurrente Kerne (minGRU/RWKV) gegenüber dem Transformer auf dem ESP8266 einen klaren Vorteil: konstanter Zustand statt wachsendem KV-Cache. Das passt gut zum Streaming von Sensordaten. Das ist eine Annahme, nicht gemessen.

### Gaps
- Keine Quelle mit Accuracy@k-Zahlen, die ich im Volltext verifizieren konnte (arXiv nicht abrufbar). Parameterzahl und Accuracy von 2402.00306 bleiben offen.
- Keine MCU-Arbeit zur Busankunftszeit- oder ETA-Vorhersage gefunden. Die Suche dazu lief nur kombiniert und lieferte nichts.

## 2. Anomalieerkennung über prädiktive Likelihood (CAN-IDS, Straßenschäden, Sturz-/Crash-Erkennung, Batteriefehler)

### Takeaway
Für CAN ist „Sprachmodell über CAN-ID-Sequenzen und NLL-Schwelle“ etablierter Stand der Technik (CAN-BERT, autoregressive RNNs). Auf echten Automotive-MCUs wurden LSTM-Autoencoder bereits profiliert. Bei Straßenschäden, Stürzen und Batterien dominiert dagegen Klassifikation (SVM, XGBoost, CNN). Likelihood-basierte generative Ansätze auf MCU sind dort kaum belegt.

### Cited Findings
**CAN-Bus**
- CAN-BERT (Alkhatib et al., 2022) sagt maskierte CAN-IDs aus beidseitigem Kontext vorher. Eine Sequenz gilt als normal, wenn die wahre ID unter den Top-Kandidaten liegt. Auf dem Car-Hacking-Datensatz liegt F1 je nach Angriff zwischen 0,81 und 0,99 — [arXiv 2210.09439](https://ar5iv.labs.arxiv.org/html/2210.09439)
- Dasselbe Paper beschreibt autoregressive Modelle (z. B. RNNs), die die nächste CAN-ID aus den vorherigen vorhersagen, und kritisiert, dass sie nur früheren Kontext nutzen und Fehlalarme erzeugen können — [arXiv 2210.09439](https://ar5iv.labs.arxiv.org/html/2210.09439)
- Laut Related Work in „Take Package as Language“ (NIDS-GPT) erkennt ein BERT-basiertes CAN-Modell Angriffe, indem es die negative Log-Likelihood der CAN-ID-Sequenz gegen eine Schwelle vergleicht — [arXiv 2412.04473](https://arxiv.org/pdf/2412.04473)
- CANMentor (Nov. 2026): Ein Cloud-LLM destilliert Wissen in fahrzeugseitige kleine Detektoren — [arXiv 2611.07853](https://arxiv.org/pdf/2611.07853)
- Ein Framework bildet neuronale Netze automatisch auf Automotive-MCUs ab und profiliert Flash, RAM und Laufzeit pro Layer für einen LSTM-Autoencoder und ein CNN-LSTM zur CAN-Intrusion-Detection. Konkrete Zahlen waren nicht abrufbar — [arXiv 2103.00201](https://arxiv.org/pdf/2103.00201)
- MULSAM (USENIX ATC '24, „Models on the Move“): mehrdimensionales LSTM mit Self-Attention für Embedded-CAN-IDS. Berichtet werden 98,81 % Genauigkeit und 1,88 ms Latenz nach Quantisierung, die Hardware war im Snippet nicht genannt — [USENIX ATC24](https://www.usenix.org/conference/atc24/presentation/xu-he)
- Echtzeitbudget: Bei 1 Mbit/s liegt die Obergrenze für IDS-Latenz pro Frame bei ca. 37,4 µs. SecCAN (FPGA-Controller) erreicht 36,5 µs bei 16 MHz — [arXiv 2505.14924](https://arxiv.org/pdf/2505.14924)
- Ein Federated-IDS auf Car-Hacking erreicht über 99 % F1 mit 81.863 trainierbaren Parametern und 1,11 MB Speicher. Laut Snippet ohne MCU-Deployment — [Suchergebnis, Cardiff/MDPI-Umfeld](https://orca.cardiff.ac.uk/id/eprint/184547/1/2026lemoinelmphil.pdf)
- CANet: unüberwachtes IDS für hochdimensionale CAN-Daten — [arXiv 1906.02492](https://arxiv.org/pdf/1906.02492)

**Straßenzustand / Schlaglöcher (IMU)**
- IoT-Inertial-Framework (2026): XGBoost in MCU-Größe plus Abnormality-Index auf triaxialen Beschleunigungsdaten, GPS-Interpolation, veröffentlichter Vibrationsdatensatz — [ia.spcras.ru](https://ia.spcras.ru/index.php/sp/article/download/17510/15586)
- ESP32-Gerät mit achsmontiertem 3-Achs-Beschleunigungssensor schätzt den International Roughness Index in Echtzeit — [arXiv 2310.05321](https://arxiv.org/pdf/2310.05321.pdf)
- PoDAS: Arduino Uno mit Ultraschall, MPU6050 und GPS. Der Beschleunigungssensor ist ein Schwellwert-Backup — [arXiv 2508.16626](https://arxiv.org/pdf/2508.16626)
- Smartphone-SVM (50 Hz Accel/Gyro) erreicht ca. 92 % Genauigkeit für Schlaglöcher — [arXiv 1710.02595](https://arxiv.org/pdf/1710.02595)
- ST AEKD-AICAR1: vortrainiertes NN auf einem Automotive-MCU klassifiziert aus 3-Achs-Beschleunigung „normal / holprig / schleudern“ — [st.com](https://www.st.com/content/st_com/en/support/learning/essentials-and-insights/smart-driving/car-digitalization-use-cases/creating-ai-for-drive-modes--how-tinyml-can-transform-driving-co.html)

**Sturz-/Crash-Erkennung (Rad, E-Scooter)**
- „TinyML-Based Fall Detection for Connected Personal Mobility Vehicles“ (CMC 2022): Accel/Gyro aus echten E-Scooter-Fahrten mit inszenierten Stürzen, Modelle auf einer energiebeschränkten Bordeinheit, Datensatz öffentlich — [techscience.com](https://techscience.com/cmc/v71n2/45829/html)
- TU-Delft-Thesis zur Fahrrad-Unfallerkennung: fusioniert IMU, Lokalisierung und Geschwindigkeit. Unfälle wurden mangels echter Crashdaten simuliert, indem das Rad gegen Objekte geschoben wurde — [TU Delft Repository](https://repository.tudelft.nl/file/File_9aa5f68b-ed42-4b59-abc1-dd9b970ef66e?preview=1)
- Preprint „Ultra-lite ML crash detection“: MCU, IMU und GPS, Crash-Simulation zur Datengenerierung. Die „130 % Genauigkeitsverbesserung“ ist selbstberichtet — [OSF/RePEc](https://ideas.repec.org/p/osf/osfxxx/b6zpc_v1.html)
- TI-Beispiel zur Sturzerkennung (Menschen) auf MSPM0 mit NPU: unter 10 mW, 0,67 ms Inferenz — [TI MCU-AI Guide](https://software-dl.ti.com/C2000/esd/mcu_ai/user_guide/examples/fall_detection_classification.html)

**Batteriefehler (E-Bike/E-Scooter)**
- Batteries 2025: hybrides CNN-LSTM mit Attention zur unüberwachten Anomalieerkennung an realen E-Bike-Akkus. Fehlerbilder sind Über- und Tiefentladung, Überhitzung, Zellungleichgewicht und interne Kurzschlüsse — [MDPI Batteries 11(10) 384](https://www.mdpi.com/2313-0105/11/10/384)
- Physik-bewusster Attention-LSTM-Autoencoder zur frühen Fehlerdiagnose ohne gelabelte Fehlerdaten, mit Alterungsvariablen (z. B. Laufleistung) zur Trennung von Degradation und Fehler — [arXiv 2512.06809](https://www.arxiv.org/pdf/2512.06809)
- Infineon/PoliMi (J. Energy Storage 2026): TinyML zur Batterie-Zustandsschätzung auf MCUs mit FFN, LSTM, GRU, TCN und LMU im Vergleich. Ein LSTM lief nach Post-Training-Quantisierung auf einem ESP32 — [polimi.it](https://re.public.polimi.it/retrieve/38c4f93b-4c1b-4283-93bd-a2748277047d/1-s2.0-S2352152X26003373-main.pdf)
- Erkennung kleiner Kurzschlüsse (2026, kein LSTM): 94 % Erkennungsrate bei 3 % Fehlalarmen — [White Rose](https://eprints.whiterose.ac.uk/id/eprint/236921/1/Advanced%20fault%20diagnosis%20in%20batteries-RSER-Manuscript%20-CLEAN.pdf)

### Inferences
- CAN-ID-Sequenzen sind der natürlichste Fall für UltraTiny. Das Vokabular ist klein (typisch zweistellige bis niedrige dreistellige Zahl von IDs pro Fahrzeug), die Sequenzen sind stark periodisch, und die NLL pro Frame ist direkt ein Anomalie-Score. Mit ~5 Token/s ist Inline-IDS bei 1 Mbit/s (Budget ~37 µs/Frame) aber unmöglich. Realistisch ist ein Offline- oder Replay-Scoring von Logs bzw. eine Demo mit verlangsamtem Replay. Das sollte man offen sagen.
- Hashed n-gram plus Mixer (geplant) ist für CAN-IDs vermutlich schon allein stark, weil die Periodizität von n-Grammen gut erfasst wird. Das wäre ein schöner Vergleich „n-gram vs. RNN vs. Transformer“ auf demselben Board.
- Bei Sturz-, Crash- und Straßenschäden ist ein generatives Likelihood-Modell gegenüber einem Klassifikator vor allem dort im Vorteil, wo es kaum gelabelte Positivbeispiele gibt. Genau dieses Problem nennen die Quellen (Crashdaten müssen simuliert werden). Man trainiert nur auf „normaler Fahrt“, und Überraschung wird zum Alarm.
- Für Batterie-BMS-Daten (Strom/Spannung/Temperatur mit 1 Hz) passt die Token-Rate gut. „Wie überrascht ist das Modell vom Spannungsverlauf unter Last?“ wäre ein didaktisch klares Bild.

### Gaps
- Keine verifizierten Parameterzahlen und MCU-Latenzen für den LSTM-Autoencoder aus 2103.00201 (Volltext nicht abrufbar).
- Hardware für die MULSAM-Latenz von 1,88 ms unbestätigt.
- Keine gefundene Arbeit, die ein autoregressives (GPT-artiges) Next-ID-Modell tatsächlich auf einem MCU betreibt.
- Keine MCU-Arbeit zur Batterie-*Fehler*erkennung mit Sequenzmodell gefunden, nur Zustandsschätzung (SoC/SoH) auf dem ESP32.

## 3. Gelernte Kompression von Telemetrie (Vorhersage plus arithmetische Kodierung)

### Takeaway
Die Theorie ist klar belegt: Kompression ist Vorhersage, und arithmetische Kodierung ist nahe optimal bei gegebenem Modell. Für GPS gibt es Prediction-plus-Arithmetic-Coding-Arbeiten (Koegel/Mauve), aber mit festen, nicht neuronalen Bewegungsmodellen. Eine verlustfreie neuronale Prädiktor-Kompression auf einem MCU mit LoRa habe ich nicht gefunden. Das ist eine Lücke und damit eine Chance.

### Cited Findings
- Delétang et al., „Language Modeling Is Compression“ (ICLR 2024): Arithmetische Kodierung ist bezüglich Kodelänge optimal, die Gesamtkompression hängt also vom Wahrscheinlichkeitsmodell ab. Bellard (2021) wird als Transformer-plus-AC-Kompression im Online-Setting zitiert — [arXiv 2309.10668](https://arxiv.org/html/2309.10668v2)
- Koegel & Mauve: Informationsgehalt einer Trajektorie bei gegebenem Bewegungsmodell, mit einem Kompressionsschema auf Basis arithmetischer Kodierung, das dieser Schranke sehr nahe kommt — [hhu.de Koegel2011c](https://publications.cs.hhu.de/library/Koegel2011c.pdf); [hhu.de Koegel2012a](https://publications.cs.hhu.de/library/Koegel2012a.pdf); [EUDL](https://eudl.eu/pdf/10.1007/978-3-642-30973-1_2)
- LSTM-Autoencoder zur (verlustbehafteten) GPS-Trajektorienkompression, laut Autoren deutlich besser als Douglas-Peucker in der diskreten Fréchet-Distanz (ICAART 2023) — [arXiv 2301.07420](https://ar5iv.labs.arxiv.org/html/2301.07420)
- Ein vortrainiertes neuronales Netz lief direkt auf eingeschränkten LoRaWAN-Geräten, getestet wurde der Trade-off zwischen Kompressionsrate und Genauigkeit (also verlustbehaftet) — [HAL hal-03312481](https://hal.archives-ouvertes.fr/hal-03312481)
- EdgeCodec: verlustbehafteter neuronaler Kompressor mit Residual-VQ für MCUs, Kompressionsraten 2560 bis 10240 — [arXiv 2507.06040](https://arxiv.org/html/2507.06040v1)
- LFZip: Prädiktion, Quantisierung und Entropiekodierung mit NLMS- oder NN-Prädiktor (fehlerbeschränkt, verlustbehaftet) — via [arXiv 2507.06040](https://arxiv.org/pdf/2507.06040.pdf)
- Klassische verlustfreie Baselines auf STM32U575ZI: LZW, Heatshrink, LZ4, FastLZ, Miniz. Binärdarstellung statt CSV verkleinert die Eingabe erheblich (Frontiers 2026) — [Frontiers](https://www.frontiersin.org/journals/computer-science/articles/10.3389/fcomp.2026.1925314/full)
- Dynamisches Bit-Packing für Sensor-Zeitreihen (verlustfrei). Die Autoren merken an, dass Forecasting-basierte Kompression verbreitet, aber rechen- und energieintensiver ist — [PMC10610793](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10610793/)

### Inferences
- Das ist der stärkste „Generative-AI-ohne-Text“-Pitch für UltraTiny. Dasselbe Modell, das sampelt, komprimiert auch: Encoder auf dem Board, Decoder auf dem PC mit identischem Modell. Die Kennzahl „Bits pro GPS-Fix“ bzw. „Bytes pro Fahrt-Minute über LoRa“ versteht jeder Mobilitätsprofi sofort, und der Vergleich gegen Heatshrink/LZ4 (Baselines aus Frontiers 2026) ist sauber messbar.
- Der geplante Pfad „hashed n-gram in Flash plus Mixer“ ist im Kern PAQ/cmix-artiges Context Mixing, also genau die Kompressionstradition. Damit ist UltraTiny-Roadmap und Telemetriekompression dieselbe Technik.
- Voraussetzung für verlustfreien Betrieb ist eine bitgenaue deterministische Integer-Arithmetik auf PC und Board. Das deckt sich mit der Paritätsanforderung PC/Board (Constitution III) und ist damit ein Feature, kein Bugfix.
- LoRa-Payloads sind klein (wenige Dutzend bis ~200 Byte je nach SF). Selbst 2 bis 4× Kompression gegenüber Rohdaten verlängert die Sendeintervalle bzw. die Batterielaufzeit spürbar. Das ist Annahme und Rechnung, keine zitierte Messung.

### Gaps
- Keine gefundene MCU-Implementierung verlustfreier neuronaler Telemetriekompression (Prädiktor plus AC). Ob ts_zip/NNCP (Bellard) bereits Zeitreihen-Ergebnisse haben, ist nicht bestätigt, weil die Suche sie nicht direkt fand.
- Keine CAN-Log-Kompression mit gelerntem Modell gefunden (nicht gezielt gesucht).

## 4. Synthetische Datengenerierung (Fahrzyklen, Trajektorien, CAN-Traces)

### Takeaway
Generative Modelle für Geschwindigkeitsprofile und Fahrzyklen sind aktiv beforscht (GAN/Normalizing Flow 2021, Diffusion 2026, physikinformierte GANs, Patente). Alles läuft auf GPU/PC. „Tiny“ oder MCU-Varianten habe ich nicht gefunden.

### Cited Findings
- Behnia et al.: bedingte Generatoren für Geschwindigkeitstrajektorien aus Chicago-GPS-Daten mit GANs und Normalizing Flows. Ein RNN kodiert die Trajektorie in einen latenten Raum. Markov-Ketten sind die klassische Baseline, erlauben aber keine konditionalen Eingaben — [arXiv 2112.08361](https://ar5iv.labs.arxiv.org/html/2112.08361)
- Physikinformierte Diffusion (Feb. 2026): 1D-U-Net-Diffusion vs. transformerbasierte CSDI auf 6.367 GPS-Mikrotrips mit kinematischen Constraints. DoppelGANger und SDV scheiterten in den Experimenten — [arXiv 2602.05028](https://arxiv.org/html/2602.05028)
- Physik-basierte GAN-Losses (Speed, Beschleunigung, Jerk) für Standardfahrzyklen, laut Autoren unter 10 % RD — [research.tec.mx](https://research.tec.mx/vivo-tec/display/AcademicArticleSCO_85179122772)
- Patent zur ML-Generierung synthetischer Fahrzyklen aus Routeninformation, Segmentierung an Stop-and-Go oder Geländewechsel — [USPTO 12607468](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12607468)
- Crash-Simulation zur Trainingsdatengenerierung, weil offene Fahrrad-Crash-Daten knapp sind — [OSF/RePEc](https://ideas.repec.org/p/osf/osfxxx/b6zpc_v1.html)

### Inferences
- Ein autoregressives Token-Modell über quantisierte Speed-Bins ist ein „Markov-Kette auf Steroiden“ und schlägt die klassische Markov-Baseline, wenn es konditioniert wird (z. B. Start-Token für Stadt/Land/Autobahn). Auf dem ESP8266 lassen sich so live neue Fahrzyklen erzeugen und z. B. auf einem Display als Kurve anzeigen. Das ist visuell eindrucksvoll, bei 5 Token/s aber eher ein „Zeitraffer“-Demo.
- Glaubwürdigkeit braucht eine statistische Validierung gegen echte Zyklen, z. B. Verteilung von Beschleunigung, Stillstandsanteil oder v·a (Leistungskennwerte), wie in der Fahrzyklus-Literatur üblich.

### Gaps
- Keine Arbeit zu generativen Modellen für CAN-Traces gefunden (nicht gezielt gesucht).
- Keine tiny- oder MCU-Generatoren für Fahrzyklen gefunden.

## 5. Data-to-Text auf dem Gerät (Sensorereignisse zu deutschen Sätzen)

### Takeaway
Fahrfeedback-NLG aus Smartphone-Sensoren gibt es (DrivingBeacon, Dual-Component-NLG 2025), meist template- oder regelbasiert mit vorgeschalteter Ereigniserkennung. On-Device-NLG mit kleinen Modellen ist eher bei Vision-Language-Modellen auf Edge-Geräten (nicht MCU) belegt. Ein MCU-Data-to-Text für Fahrberichte habe ich nicht gefunden.

### Cited Findings
- DRIVINGBEACON: Fahrverhaltensfeedback, Text aus Gyroskop-, GPS- und Beschleunigungsdaten des Smartphones (NLG4Health 2022) — [ACL Anthology](https://preview.aclanthology.org/moar-dois/2022.nlg4health-1.1.pdf)
- End-to-End-System mit Dual-Component-NLG-Engine (2025): rechtlich begründete Sicherheitstipps plus verhaltenstheoretische Berichte, ausgelegt auf intermittierende Konnektivität und verrauschte Sensoren, mit dynamischen Schwellen — [arXiv 2509.04478](https://arxiv.org/html/2509.04478v1)
- „Keeping it Local, Tiny and Real“ (2025): kleine Vision-Language-Modelle auf Edge-Geräten für automatische Berichte aus multimodalen Sensoren, die Inhalte bleiben lokal — [arXiv 2511.02507](https://arxiv.org/html/2511.02507v1)
- LREC 2022: Drohnen-Sensorrohdaten werden über Description Logic als Zwischenrepräsentation in Übergabenachrichten übersetzt, mit vorgeschlagenem On-Device-Modell. Manche Data-to-Text-Modelle erreichen nur ~20 % faktische Korrektheit — [ACL Anthology LREC 2022.745](https://aclweb.org/anthology/2022.lrec-1.745.pdf)

### Inferences
- Für UltraTiny ist das die Brücke zwischen dem bestehenden deutschen Zeichen-LM und der Mobilitätswelt. Ein kleiner Klassifikator oder ein Likelihood-Detektor erkennt Ereignisse (Bremsung, Schlagloch), die kompilierte Faktentabelle hält die Zahlen, und das LM formuliert die Sätze. Die 20-%-Faktizitätswarnung aus LREC 2022 spricht dafür, Zahlen nicht vom LM „erfinden“ zu lassen, sondern als Slot aus der Faktentabelle zu übernehmen (Constrained/Template-Hybrid).
- Bei ~5 Token/s (Zeichen) dauert ein Satz wie „3 starke Bremsungen auf 12 km“ (~30 Zeichen) ca. 6 s. Für einen Fahrtbericht am Ende der Fahrt ist das akzeptabel.

### Gaps
- Keine MCU-Implementierung von Data-to-Text für Fahrberichte gefunden.
- Keine deutschsprachigen Datensätze für Fahrbericht-NLG gefunden (nicht gezielt gesucht).

## 6. Öffentliche Datensätze und Lizenzen

### Takeaway
Belegt sind: GeoLife (MSR, nur nicht-kommerziell), HCRL Car-Hacking (für akademische Zwecke freigegeben, Zitierpflicht, keine formale Lizenz genannt), comma2k19 (MIT), Citi Bike (eigene Datenlizenz, weitgehend frei nutzbar), E-Scooter-Sturz-Datensatz (öffentlich, Lizenz nicht geprüft), Vibrationsdatensatz aus dem IoT-Pothole-Framework. Die Lizenzen von T-Drive, OpenSky und den NASA-Batteriedaten konnte ich nicht belegen.

### Cited Findings
- GeoLife GPS Trajectories (Microsoft Research): Die User Guide v1.2 enthält ein Microsoft Research License Agreement „Non-Commercial Use Only“ — [MS User Guide 1.2](https://microsoft.com/en-us/research/wp-content/uploads/2016/02/User20Guide-1.2.pdf); Download: [microsoft.com](https://www.microsoft.com/en-eg/download/details.aspx?id=52367)
- HCRL Car-Hacking Dataset: „For academic purposes, we are happy to release our datasets“, mit Bitte um Zitation. Keine formale Lizenz genannt — [HCRL](https://sites.google.com/hksecurity.net/hcrl/Datasets/car-hacking-dataset)
- ROAD-Datensatz und Leitfaden zu CAN-IDS-Daten — [arXiv 2012.14600](https://arxiv.org/pdf/2012.14600); Kidmose CANid Dataset (KCID) für Fahrer-Authentifizierung — [arXiv 2510.25856](https://arxiv.org/pdf/2510.25856)
- comma2k19: MIT laut Hugging Face Dataset Card und academictorrents. Inhalt: Pendlerfahrten für Pose-Estimation und Mapping (u. a. CAN, GNSS, IMU) — [Hugging Face](https://huggingface.co/datasets/commaai/comma2k19); [GitHub](https://github.com/commaai/comma2k19); [academictorrents](https://academictorrents.com/details/65a2fbc964078aff62076ff4e103f18b951c5ddb)
- Citi Bike System Data: Die Data License Agreement von Lyft Bikes and Scooters gewährt eine nicht-exklusive, gebührenfreie, unbefristete Lizenz zu Analyse, Modifikation, Verbreitung und Nutzung „for any lawful purpose“. Mirrors (data.gov, AWS Marketplace) haben abweichende oder fehlende Angaben — [Citi Bike Data License](https://ride.citibikenyc.com/data-sharing-policy); [System Data](https://citibikenyc.com/system-data)
- E-Scooter-Sturzdaten (TinyML PMV Fall Detection), als öffentlich angegeben — [techscience.com](https://techscience.com/cmc/v71n2/45829/html)
- Vibrationsdatensatz zur Schlaglocherkennung (IoT-Inertial-Framework 2026), veröffentlicht — [ia.spcras.ru](https://ia.spcras.ru/index.php/sp/article/download/17510/15586)
- Zenodo-Record im Kontext Fahrrad-/Scooter-Sturz (Mai 2024), Inhalt und Lizenz nicht geprüft — [Zenodo 14816701](https://zenodo.org/records/14816701)

### Inferences
- Für einen Demo-Prototyp kommen ohne Lizenzunsicherheit am ehesten comma2k19 (MIT: CAN, GNSS, IMU in einem Paket, also ideal für Speed-, CAN- und IMU-Token) und Citi Bike (Haltestellen-Sequenzen für „nächste Station“) in Frage. HCRL Car-Hacking ist der De-facto-Benchmark für CAN-IDS (akademisch).

### Gaps
- T-Drive, OpenSky, NASA PCoE Battery, Pothole-Datensätze (Kaggle/Zenodo) sowie Oxford/CALCE/Severson-Batteriedaten: Lizenzen nicht belegt (nicht gesucht bzw. ohne Ergebnis). Aus dem Gedächtnis, *unverifiziert*: OpenSky hat für historische Daten Nutzungsbedingungen mit Einschränkung auf Forschung/nicht-kommerziell, NASA-PCoE-Daten gelten als frei verfügbar. Vor Verwendung prüfen.
- GTFS-Realtime-Feeds (Bus/Bahn-Positionsereignisse) und Ladesession-Datensätze (z. B. ACN-Data) wurden nicht recherchiert.

## 7. Welche Demo wäre für Mobilitätsprofis am eindrucksvollsten und glaubwürdigsten?

### Takeaway
Eigene Einschätzung, durch die obigen Quellen gestützt: Am stärksten ist ein **„ein Modell, drei Funktionen“-Demo auf CAN- oder Fahrtelemetrie (comma2k19)**. Dasselbe winzige Next-Token-Modell auf dem ESP8266 (1) **komprimiert** Telemetrie verlustfrei für LoRa (Bits/Sample vs. LZ4/Heatshrink), (2) **bewertet** Anomalien über Surprise/NLL (CAN-Injection oder harte Bremsung) und (3) **generiert** plausible Fahrprofile. Als Bonus (4) formuliert das bestehende deutsche Zeichen-LM eine Fahrzusammenfassung.

### Cited Findings
- Kompression hängt bei arithmetischer Kodierung nur von der Güte des Vorhersagemodells ab. Prädiktion und Kompression sind dieselbe Fähigkeit — [arXiv 2309.10668](https://arxiv.org/html/2309.10668v2)
- NLL-über-CAN-ID-Sequenz als Anomalie-Score ist in der Literatur etabliert — [arXiv 2412.04473](https://arxiv.org/pdf/2412.04473); [arXiv 2210.09439](https://ar5iv.labs.arxiv.org/html/2210.09439)
- Verlustfreie neuronale Prädiktorkompression auf MCU/LoRa ist in der gefundenen Literatur nicht belegt, bisherige Arbeiten sind verlustbehaftet — [HAL hal-03312481](https://hal.archives-ouvertes.fr/hal-03312481); [arXiv 2507.06040](https://arxiv.org/html/2507.06040v1)
- Verlustfreie MCU-Baselines (LZ4, Heatshrink usw.) sind auf STM32 vermessen und liefern einen sauberen Vergleich — [Frontiers 2026](https://www.frontiersin.org/journals/computer-science/articles/10.3389/fcomp.2026.1925314/full)
- Echte Crashdaten sind knapp und werden simuliert. Ein Modell, das nur auf Normalfahrten trainiert, umgeht das Labelproblem — [TU Delft](https://repository.tudelft.nl/file/File_9aa5f68b-ed42-4b59-abc1-dd9b970ef66e?preview=1); [OSF](https://ideas.repec.org/p/osf/osfxxx/b6zpc_v1.html)

### Inferences
- **Warum Kompression als Kern:** messbar (Bits/Sample, Bytes/Fahrtminute), ehrlich (verlustfrei, Decoder am PC rekonstruiert bitgenau), wirtschaftlich relevant (LoRa- oder NB-IoT-Airtime, Flottenkosten) und neu (kein MCU-Beleg gefunden). Die Geschwindigkeitsgrenze von ~5 Token/s schadet hier wenig, weil Telemetrie mit 1 Hz anfällt. Zudem nutzt es direkt die geplante n-gram-plus-Mixer-Roadmap.
- **Warum Anomalie als zweiter Akt:** Die Surprise-Kurve live auf dem Display („Modell ist überrascht“), wenn man eine CAN-Injection aus HCRL einspielt oder am Rad eine Vollbremsung macht, ist sofort verständlich. Grenze: Inline-CAN-IDS bei 1 Mbit/s ist unrealistisch (Budget ~37 µs/Frame laut SecCAN), also Replay oder Log-Scoring ehrlich deklarieren.
- **Ranking (eigene Einschätzung):** 1) Telemetriekompression plus Anomalie-Score (CAN oder Speed/IMU, comma2k19). 2) „Nächste Haltestelle / nächste Station“ als Token-LM (Citi Bike, GTFS), leicht verständlich, aber weniger technisch neu. 3) Batterie-Surprise (E-Bike, V/I/T bei 1 Hz), sehr relevant für Mikromobilität, aber offene Datensätze mit Fehlern sind schwierig. 4) Fahrzyklus-Generator, schön visuell, aber Generierung allein wirkt auf Profis eher als Spielerei. 5) Data-to-Text auf Deutsch, starker Abschluss, aber nur als Ergänzung.
- **Brett:** Für IMU mit 50 bis 100 Hz oder mehrere Kanäle gleichzeitig ist der ESP8266 knapp. Das ESP32-S3 mit SIMD-Vektorbefehlen bzw. das RP2350 mit FPU und mehr SRAM wäre für Phase 2 sinnvoll. Das ist eine Annahme, keine Messung.

### Gaps
- Keine Quelle, die die Wirkung solcher Demos auf Mobilitätsfachpublikum bewertet. Das Ranking ist reine Einschätzung.
- Edge-Impulse-Fallstudien im Mobilitätsbereich wurden nicht recherchiert (Tool-Budget).
