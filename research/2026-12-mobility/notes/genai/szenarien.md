# Mobility scenarios for cheap, offline, on-device generative models (UltraTiny, Dec 2026)

Scope note: Everything tagged **[Assessment]** is my own judgment, not a sourced fact. UltraTiny's actual capabilities (model size, tokens/s on ESP8266/ESP32) were not researched here; scenarios assume "small next-token model over a short token vocabulary, KB-to-low-MB weights".

## Q1: Pain points and numbers: where does a cheap offline token predictor help in mobility?

### Takeaway
The strongest documented pain points are the cost of the radio, not of compute: LoRaWAN allows ~51 byte payloads at slow data rates and TTN's community network caps uplink airtime at 30 s/day per device. Tracker battery life also scales with message frequency (10 years at 1 fix/day vs 2 years at 1 fix/hour). Add charging failure rates of roughly 1 in 7 sessions and dead zones (tunnels, rural roads) where cloud AI stops working. A model that predicts the next token can shrink or skip transmissions (send only what the model did not predict), flag anomalies by low likelihood, and generate text or speech locally.

### Cited Findings
**Bandwidth / airtime (LoRaWAN)**
- EU868 at DR0–DR2: max application payload 51 bytes (MAC payload 59 bytes) — [RAKwireless RUI3 appendix](https://docs.rakwireless.com/product-categories/software-apis-and-libraries/rui3/appendix); see also [Semtech packet size considerations](https://lora-developers.semtech.com/library/tech-papers-and-guides/the-book/packet-size-considerations) and [TTN EU868 regional parameters](https://www.thethingsnetwork.org/docs/lorawan/regional-parameters/eu868/)
- TTN Fair Use Policy: 30 s uplink airtime per node per day, 10 downlinks per day — [TTN duty cycle docs](https://www.thethingsnetwork.org/docs/lorawan/duty-cycle/index.html); [TTN forum: Fair Use Policy explained](https://www.thethingsnetwork.org/forum/t/fair-use-policy-explained/1300). Actility states a similar 30 s/day guideline for its public networks — [Actility](https://www.actility.com/understanding-duty-cycle-lorawan/)
- The regulatory 1% duty cycle in EU868 sub-bands is separate from fair use. A ~55 byte packet at DR5 takes ~123 ms of airtime, after which the device must wait ~12.3 s on that sub-band — [TTN duty cycle docs](https://www.thethingsnetwork.org/docs/lorawan/duty-cycle/index.html); [Actility](https://www.actility.com/understanding-duty-cycle-lorawan/)
- Note: these are secondary/vendor docs. The authoritative source is LoRa Alliance RP002 Regional Parameters (not fetched).

**Battery life vs. message rate (cellular IoT)**
- Digital Matter Yabby Edge Cellular (Nordic nRF9160): up to 10 years at once-daily position updates, about 2 years at hourly updates — [Nordic Semiconductor news](https://www.nordicsemi.com/Nordic-news/2021/06/Digital-Matters-Yabby-Edge-Cellular-uses-Nordic?lang=en)
- NB-IoT/LTE-M lifetimes up to 10 years (the 3GPP target) are possible only with proper traffic profile, coverage and network configuration — [arXiv 2106.13286](https://arxiv.org/abs/2106.13286)
- NB-IoT study: at 6 messages/day, optimizing configuration extends lifetime from 8.5 to 30 years. Message pattern dominates energy — [arXiv 1810.00847](https://arxiv.org/pdf/1810.00847)
- LTE-M attach and transmission draw ~150–250 mA for seconds (practitioner guide, not peer-reviewed) — [dev.to asset tracker guide](https://dev.to/applekoiot/designing-years-long-asset-trackers-on-lte-mnb-iot-nrf9160-gnss-and-real-time-wake-3bf4)
- Parking sensors: Bosch Parking Lot Sensor (LoRaWAN, magnetometer + radar) rated up to 5 years on a 1200 mAh Li-SOCl2 battery that is not replaceable. It reports state changes within ~35 s — [LoRa Alliance datasheet](https://lora-alliance.org/wp-content/uploads/2019/07/parking-lot-sensor-datasheet.pdf); [TagoIO listing](https://tago.io/devices/lorawan-actility/bosch-parking-lot-sensor); [Helium docs](https://docs.helium.com/network-iot/devices/ready-to-use/bosch/tps110)

**Cellular data cost**
- 1NCE Lifetime Flat: one-time €10–12 per SIM for 10 years, 500 MB + 250 SMS. Sources disagree (€12 on the product page vs. €10 + €1 SIM in older and Telekom pages). The price list shows pay-per-use at €2.60/GB (Zone 1) — [1NCE pricing](https://www.1nce.com/en-eu/1nce-connect/pricing); [1NCE price list PDF](https://a.storyblok.com/f/335000/x/bed0f1009c/1nce_gmbh_price_list_en.pdf); [Telekom press](https://www.telekom.com/en/media/media-information/archive/pay-once-use-over-ten-years-533898)
- 500 MB over 10 years works out to ~137 KB/day. [Assessment]: this budget fits a few position fixes a day. It does not fit continuous high-rate telemetry, so on-device reduction matters even when the data plan is cheap.
- AWS IoT FleetWise charges $0.60 per vehicle per month (first 10k vehicles), plus messaging and storage — [AWS FleetWise pricing](https://aws.amazon.com/iot-fleetwise/pricing/)
- Soracom argues that flat-rate data plans at fleet scale hurt micromobility unit economics, and that idle scooters need far less data than ones streaming diagnostics (vendor view) — [Soracom](https://soracom.io/cellular-connectivity-for-escooters/)
- Cisco customer testimonial: monthly per-car network cost in Europe dropped 88% (vendor claim) — [Cisco](https://www.cisco.com/c/en/us/solutions/collateral/internet-of-things/iot-fleet-intelligent-cellular-connect-uc.html)

**Charging reliability (diagnosis gap)**
- P3 analysis of >20,000 CCS sessions: charging success rate rose from 49% (2021) to 86% (2025), so ~1 in 7 sessions still fails — [P3 Charging Success Rate](https://p3-group.com/Insights/charging-success-rate/); [electrive, Mar 2026](https://www.electrive.com/2026/03/25/charging-success-rate-a-new-metric-to-make-ev-charging-more-reliable/)
- Measurement signals are split across vehicle, charging station, backend and payment terminal, and each captures only part of the process. That is why a "Charging Success Rate" KPI set is proposed — [electrive](https://www.electrive.com/2026/03/25/charging-success-rate-a-new-metric-to-make-ev-charging-more-reliable/)
- Uscale 2025 survey (~1,600 drivers): 9 in 10 have experienced charging errors, 30% often. ADAC autumn 2025 motorway test: almost a third of sites had at least one defective charge point — [elektroauto-news](https://www.elektroauto-news.net/news/laden-in-deutschland-jeder-fuenfte-vorgang-scheitert)
- Nov 2026: a broad German alliance was formed to improve charging quality — [electrive, 29 Nov 2026](https://electrive.com/2026/11/29/broad-alliance-aims-to-improve-charging-quality-for-evs-in-germany)
- ESP32-based TinyML has been tested hands-on for cybersecurity in EV charging infrastructure — [arXiv 2404.16894](https://arxiv.org/html/2404.16894v3)

**Connectivity gaps (tunnels, rural)**
- ENERZAi: in tunnels, underground parking, mountain roads and rural stretches, cloud voice AI "simply stops working" (vendor view) — [edge-ai-vision.com, Jul 2026](https://www.edge-ai-vision.com/2026/07/in-cabin-voice-agent-at-the-edge-redefining-the-drive/)
- Rural bus stops: the dresden elektronik "Green Station" e-paper display targets rural areas. It runs on solar or battery and receives data via DAB+ or mobile radio (press release, no deployment data) — [pressebox](https://pressebox.com/pressrelease/dresden-elektronik-ingenieurtechnik-gmbh/more-information-for-the-passenger-due-to-e-paper/boxid/813465)
- Tannheim (Austria): Papercast e-paper stops, with a stand-alone solar option intended for remote locations — [Papercast Tannheim case study](https://www.papercast.com/wp-content/uploads/2018/04/Papercast_Tannheim_Case_Study.pdf); [Intelligent Transport](https://www.intelligenttransport.com/?p=65060)

**Accessibility**
- The federal mFUND project OD2Guide (2021–2024) prototyped an audio wayfinding platform with an AI chatbot for blind and low-vision public transport users, using beacons in signage — [BMV mFUND OD2Guide](https://www.bmv.de/SharedDocs/DE/Artikel/mFUND/Projekte/od2guide.html)
- BVG is introducing "talking vehicles" and a "talking app" for buses and trams — [BVG press release](https://www.bvg.de/de/unternehmen/medienportal/pressemitteilungen/auf-den-ton-kommt-es-an)
- MVG Munich beacon pilot (CIVITAS ECCENTRIC) for blind metro users — [CIVITAS](https://civitas.eu/news/app-developed-for-blind-and-visually-impaired-metro-users-in-munich)

### Inferences
- [Assessment] The "energy per transmitted byte" argument is the most defensible pitch. Battery life is set by how often the radio is used, so a model that predicts the next value (and sends only surprises or residuals) turns model quality directly into battery years or fewer uplinks. A few KB of model weights on a €2–5 MCU is cheap against a 5–10 year sealed-battery device.
- [Assessment] 51 bytes per LoRaWAN uplink is the natural unit of a demo: "We fit X seconds of trajectory / Y log lines into one 51-byte packet."
- [Assessment] Charging is the most emotionally loaded German mobility pain point (1 in 7 failures, alliance just formed). An "explain the error in plain language at the charger, offline" demo connects to a debate that is already running.

### Gaps
- No source found quantifying the share of fleet telemetry that is redundant/predictable (e.g. "x% of scooter pings are unchanged parked positions"). Do not cite a number.
- No published per-e-scooter cellular cost found.
- No source compared the energy of on-MCU inference with the energy of radio transmission per byte.
- No 2024–2026 German rural e-paper deployment data found.

## Q2: Industry and academic examples of edge or generative AI in these segments

### Takeaway
Edge AI in mobility is well established for classification and condition monitoring (Siemens rail bogie vibration, CAN intrusion detection, scooter sidewalk detection). In 2026, *generative* on-device models in mobility are mainly in premium cars (Mercedes/Liquid AI, FEV/Microsoft Phi-4-mini on Nvidia) and in research on GPT-style trajectory models and LLM-based transport data compression. I found nothing showing generative models on few-euro microcontrollers in mobility, which is UltraTiny's niche (absence of evidence, not proof of absence).

### Cited Findings
- Mercedes-Benz is adding an on-board voice assistant that processes locally (reportedly from 2027 E-Class/CLE), complementing cloud LLMs. A report also names a Liquid AI partnership targeting H2 2026 — [TechRound](https://techround.co.uk/artificial-intelligence/mercedes-benz-is-moving-small-ai-models-into-its-cars-how-much-of-the-clouds-work-can-they-take-on/); [S&P AutoTechInsight](https://autotechinsight.spglobal.com/main/news/view/printer-friendly?id=5289456)
- FEV + Microsoft + Nvidia (Jul 2026): Phi-4-mini-instruct on DRIVE AGX for offline cabin voice control, as a local fallback for cloud LLMs — [Automotive World](https://www.automotiveworld.com/news/fev-and-microsoft-bring-offline-ai-to-vehicle-cabins/)
- AWS reference design: small language models (e.g. Llama 3.2) for disconnected in-vehicle scenarios — [AWS guidance](https://docs.aws.amazon.com/solutions/in-vehicle-ai-assistant-on-aws/)
- Pi-talk (2025): an SLM for passenger-vehicle dialogue running entirely on embedded hardware — [Duke Scholars](https://scholars.duke.edu/publication/1818479)
- Siemens Mobility RRX (Rhein-Ruhr-Express): acceleration sensors on wheels and bogies, with algorithms detecting anomalies; data flows to Railigent X. TÜV SÜD validated near-100% availability (through Sep 2024; vendor claim) — [Siemens RRX AI story](https://www.siemens.com/global/en/company/stories/digital-transformation/rrx-ai.html)
- Yarra Trams (Melbourne) is trialling Siemens Railigent X for D-Class tram remote condition monitoring (LinkedIn post, no results) — [LinkedIn](https://es.linkedin.com/in/markghibril)
- TIER (2020 AWS case study): plan to use AWS IoT Greengrass so scooters act locally on their data (stated intent, not outcomes) — [AWS TIER case study](https://aws.amazon.com/solutions/case-studies/tier-mobility/)
- Ericsson: cellular IoT can create up to USD 460k annual value for an e-scooter operator (city of 1M people, 3,500 scooters), mainly through longer vehicle lifespan — [Ericsson](https://www.ericsson.com/en/news/2021/11/how-to-maximize-iot-to-advance-the-micromobility-market)
- E-scooter sidewalk-versus-road detection from IMU data with a DNN (preprint); a patent "Sidewalk detection for electric scooters" also exists — [arXiv 2302.12720](https://arxiv.org/abs/2302.12720); [USPTO 11107349](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/11107349)
- CAN-BERT applies a BERT-style language model to sequences of CAN arbitration IDs for intrusion detection, i.e. treating bus traffic as a token stream — [arXiv 2210.09439](https://arxiv.org/pdf/2210.09439). Embedded CAN anomaly detection on cost-effective hardware — [PMC10674584](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10674584/). Survey of in-vehicle network anomaly detection 2015–2023 — [arXiv 2409.07505](https://arxiv.org/html/2409.07505v1)
- TransCompressor: LLM-powered compression of multimodal transport sensor data (barometer, speed, altitude) from buses, taxis and metro. It skip-samples data and reconstructs it in the cloud (not lossless) — [arXiv 2411.16020](https://arxiv.org/abs/2411.16020)
- LLM next-token probabilities fed into an arithmetic coder give lossless compression. The approach has been shown for text, audio and images, and floating-point non-determinism can break decoding — [arXiv 2601.02875](https://arxiv.org/pdf/2601.02875); [patent US12547833B2](https://patents.google.com/patent/US12547833B2/en)
- GPT-style mobility models: TrajGPT (trajectory infilling and next-location prediction), MobilityGPT (autoregressive synthetic trajectories using road-network constraints) and Pretrained Mobility Transformer (tokenized areas; next location, imputation, generation) — [arXiv 2411.04381](https://arxiv.org/html/2411.04381v1); [arXiv 2402.03264](https://arxiv.org/html/2402.03264v3); [arXiv 2406.02578](https://arxiv.org/html/2406.02578v1)
- Papercast solar e-paper real-time displays piloted by BVG ("Grüne Haltestelle"), Bonn SWB and FlixBus Heidelberg (vendor case studies, 2017–2019) — [Papercast Berlin](https://www.papercast.com/wp-content/uploads/2018/04/Papercast_Berlin_Case_Study.pdf); [Mass Transit (Bonn)](https://www.masstransitmag.com/technology/press-release/12430278/papercast-bonn-gets-smart-with-papercast-e-paper-bus-stop-displays); [Papercast FlixBus](https://www.papercast.com/wp-content/uploads/2019/03/Papercast_Flixbus_Case_Study.pdf)

### Inferences
- [Assessment] The literature already treats mobility data as token sequences (CAN IDs in CAN-BERT, tokenized locations in PMT/TrajGPT). This gives UltraTiny an academic anchor: "the same idea as TrajGPT/CAN-BERT, shrunk to a €3 chip".
- [Assessment] Automotive OEMs validate the "offline generative fallback" narrative at the €1000+ compute level (Nvidia DRIVE). UltraTiny can position itself as the radical low end of the same trend.

### Gaps
- Not found: concrete edge-AI pilots by Bosch, Continental, Hitachi Rail, Vianova, Dott or Swiss Transit Lab in this research round (search budget). Their absence here does not mean no pilots exist.
- No evidence of generative models on ESP-class MCUs in a mobility context.

## Q3: Candidate scenarios (objective: 10–15 across segments)

### Takeaway
Fourteen scenarios across seven segments, listed below. Each pairs a documented pain point (Q1/Q2 sources) with one of the generative-model functions: predict/compress, likelihood anomaly detection, text generation, free-text→command, or synthetic data. All UltraTiny feasibility statements are [Assessment].

### Cited Findings
(The scenario list itself is design work, so it is [Assessment]. Bracketed source references point to the facts cited in Q1/Q2.)

| # | Segment / device | What the model does | Why on-device / offline / cheap | Training data | One-sentence demo pitch |
|---|---|---|---|---|---|
| 1 | Logistics: LoRaWAN parcel/pallet or cargo-bike tracker | Predictive compression: model predicts next GPS cell/token, only surprises (or arithmetic-coded residual) are sent | 51-byte payloads, 30 s/day TTN airtime, battery life scales with message rate (10 y daily vs 2 y hourly) [LoRaWAN, Yabby] | Historic tracks of the same routes (tokenized grid cells + time buckets) | "One 51-byte LoRa packet now carries a whole hour of cargo-bike route, because the chip already knows where it's going." |
| 2 | Micromobility: e-scooter / e-bike IoT controller | Telemetry "silence when predictable": only report when observed state has low model likelihood (parked, unchanged); summarize trip as tokens | Per-vehicle data and messaging costs at fleet scale; idle vehicles need less data [Soracom, FleetWise, 1NCE] | Fleet telemetry logs (state, battery, IMU events) | "This €3 chip decides which scooter pings are news, and the rest never touch the network." |
| 3 | Micromobility: scooter vandalism / tipping / sidewalk riding | Likelihood-based anomaly detection over IMU event tokens (abnormal sequence = low probability), no labelled attack data needed | Detect locally and in real time, without streaming IMU data [sidewalk detection research] | Normal ride IMU sequences | "The scooter knows what a normal ride feels like and raises the alarm when the sequence makes no sense." |
| 4 | E-mobility: AC charge point / wallbox | Turn OCPP/error-code event sequences into a plain-language diagnosis ("Card read OK, vehicle stopped at 80% — likely vehicle-side limit") shown on the display; flag unusual sequences | ~1 in 7 sessions fail. Diagnosis signals are fragmented across vehicle, CPO and backend, and many cheap AC points have minimal electronics [P3, electrive, ADAC] | OCPP session logs labeled with outcome | "The charger explains its own failure in plain German, offline, before you call the hotline." |
| 5 | E-mobility: charge-session log compression for CPO backend | Learned compressor for OCPP message streams (highly repetitive) | Reduces backend traffic from thousands of points; low-cost retrofit | OCPP logs | "Charging point logs at a fraction of the size, decoded by the same model in the backend." |
| 6 | Public transport: rural solar e-paper bus stop | Generate the next departures and "likely delay" text locally from the timetable plus the last received sparse update; generate multilingual or simple-language text | Stops without power or connectivity; DAB+/mobile only intermittent [dresden elektronik, Papercast Tannheim] | Timetable + historic punctuality | "A bus stop with no grid and no 4G that still tells you, in three languages, when the next bus is probably coming." |
| 7 | Accessibility: talking stop / vehicle beacon | Generate short spoken-style announcements (text → token stream → simple TTS/phonemes) on button press; multilingual | Blind users need audio at the stop. An offline device is cheap to put at thousands of stops [OD2Guide, BVG talking vehicles] | Announcement templates + stop names | "Press the button on the pole and the €5 stop reads the next departures aloud, no app needed." |
| 8 | Rail: onboard sensor node in tunnel sections | Buffer and compress vibration/event token streams during no-connectivity sections; anomaly score via likelihood | Tunnels mean no uplink. Siemens RRX shows the value of bogie vibration anomaly detection [Siemens RRX, ENERZAi] | Normal-run vibration features per segment | "The bogie sensor remembers what normal sounds like and only reports what surprised it, even in the tunnel." |
| 9 | Automotive: OBD-II / CAN retrofit dongle | Language model over CAN ID sequences; low likelihood = intrusion/fault (CAN-BERT idea on a microcontroller) | Cheap retrofit for older fleets; no cloud round trip [CAN-BERT, PMC10674584] | Recorded CAN traces of normal driving | "CAN-BERT on a €3 chip: the dongle notices when your car's bus stops making sense." |
| 10 | Automotive / fleet: driver's free text → structured command | Translate short free text or keyword input ("tank leer A7 km 120") into a structured report token sequence (code, location, severity) | Cab without connectivity; a structured message fits in one LPWAN uplink [LoRaWAN payload] | Pairs of driver messages and structured damage/incident codes | "The driver types a sentence, the chip turns it into a 20-byte incident report that goes out over LoRa." |
| 11 | Traffic management: roadside counter / parking sensor | Predict the next occupancy/count; transmit only deviations; detect sensor faults by likelihood | Sealed 5-year batteries in parking sensors [Bosch TPS110] | Historic occupancy time series per bay | "The parking sensor already knows Tuesday 8 am; it only radios when Tuesday is different." |
| 12 | Shared mobility / planning: synthetic trip generator | Generate synthetic OD trips or trajectories on-device (MobilityGPT-style, miniaturized) for privacy-preserving data sharing or test data | Raw trips are personal data; generating on the device or vehicle means raw data never leaves [TrajGPT, MobilityGPT, PMT] | Local trip history | "The bike never uploads a single real trip, only statistically similar fake ones." |
| 13 | Cycling: bike computer / cargo bike | Next-turn / route continuation prediction offline, plus a "ride summary" generated in text | Offline in the countryside; battery | Rider's own past routes | "My bike computer finishes my sentence: it predicts my next turn without maps or cloud." |
| 14 | Public transport: in-seat or onboard info node | Delay or disruption text generator from coded operator events (code → passenger-friendly multilingual text) | Template systems are rigid; cheap per-seat units; offline during tunnels [ENERZAi] | Historic disruption messages paired with codes | "Code 47 becomes 'Signal fault ahead, about 5 minutes, connection to S3 should still work', generated on the seat." |

### Inferences
- [Assessment] Strongest LinkedIn candidates for a mobility decision-maker audience in Germany:
  1. **#4 Charging point explains its own failure.** It hits the most-discussed German e-mobility pain (CSR 86%, ADAC defects, Nov 2026 quality alliance), the result is visible, and it is easy to demo with a screen.
  2. **#1 / #11 "Prediction = compression = battery years".** It speaks the language of IoT/fleet budgets (bytes, airtime, battery life), shows a clear number (packets saved), and stays honest to what a tiny model can do.
  3. **#6 / #7 Rural or accessible bus stop.** Strong public-sector/ÖPNV resonance (Mobilitätswende ländlicher Raum, accessibility), and emotionally shareable.
  4. **#9 CAN-BERT on a €3 chip.** It ties into a known academic reference and appeals to the automotive and security crowd.
- [Assessment] Scenarios 1, 2, 5, 8, 11 and 13 exploit what a tiny next-token model is actually good at (predicting structured, repetitive streams). Scenarios 6, 7, 10 and 14 need fluent text and are riskier for output quality on a very small model; constraining vocabulary and templates would help.
- [Assessment] Lossless predictive compression requires bit-exact model execution on both encoder (MCU) and decoder (backend). Integer or fixed-point inference helps here, given the documented floating-point divergence risk [arXiv 2601.02875].

### Gaps
- No direct evidence (surveys, LinkedIn engagement data) on which scenarios resonate most with mobility decision-makers. The ranking above is judgment only.
- UltraTiny throughput and model capacity on ESP8266/ESP32 were not checked against each scenario's latency needs.
- Not researched: legal/regulatory constraints (irrelevant per brief), hardware BOM for each demo.
