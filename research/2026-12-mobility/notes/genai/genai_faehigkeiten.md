# Generative KI auf Mikrocontrollern jenseits von Chat – Fähigkeiten für einen Mobility-PoC (Stand Dez. 2026)

Methodische Hinweise: 15 Tool-Aufrufe. In dieser Cloud-Session waren hackaday.com, huggingface.co und learn.arm.com nicht erreichbar (DNS-Block), daher stammen viele Zahlen aus Suchergebnis-Auszügen und Sekundärquellen (Hackster, CNX, Electronicsforu, Circuit Digest), nicht aus Primärquellen. Zahlen, die nur aus Sekundärquellen stammen, sind entsprechend markiert. Primär gelesen: README von slvDev/esp32-ai (raw.githubusercontent.com).

## 1. Text: kleine Sprachmodelle auf MCUs (TinyStories-Größe, llama2.c-Portierungen, Char-Modelle)

### Takeaway
Auf dem ESP32-S3 laufen TinyStories-Modelle von 260K bis 28,9M Parametern mit etwa 1,5–33 Token/s. Für den ESP8266 fand ich keinen llama2.c-Port. UltraTiny (0,6M Parameter, int8, ca. 5 Zeichen/s, ohne FPU) liegt damit am unteren Ende dessen, was öffentlich dokumentiert ist, und ist auf dieser Plattform praktisch ohne Vorbild.

### Cited Findings
- Der 260K-Parameter-TinyLlamas-Checkpoint (TinyStories) erreicht auf dem ESP32-S3 mit 2 MB PSRAM ca. 32,8 Token/s mit ESP-DSP-SIMD. Das ist eine Selbstangabe im Repo — [doryiii/esp32-llm](https://github.com/doryiii/esp32-llm)
- Derselbe Modelltyp braucht ca. 1 MB RAM. Der Autor wählte deshalb den ESP32-S3 mit 2 MB PSRAM und kam mit beiden Kernen und ESP-DSP-Skalarprodukten auf ca. 19 Token/s — [jstephencorey/esp32-llm](https://github.com/jstephencorey/esp32-llm); [Hackster: Microcontrollers Telling Micro Stories](https://www.hackster.io/news/microcontrollers-telling-micro-stories-0ff88720278c)
- Bei eric-humane/esp32-llm sind das 1-MB-Modell und der Tokenizer in die Firmware eingebaut — [eric-humane/esp32-llm](https://github.com/eric-humane/esp32-llm)
- Ein 28,9M-Parameter-Modell (TinyStories) läuft auf dem ESP32-S3 (512 KB SRAM, 8 MB PSRAM, 16 MB Flash) mit 4-Bit-Quantisierung (14,9 MB) und 9,88 Token/s; die Rechenzeit liegt bei 94,9 ms pro Token. 25M der Parameter stecken als Per-Layer-Embeddings (Idee aus Gemma 3n) in einer Flash-Lookup-Tabelle. Pro Token werden nur ca. 6 Zeilen (~450 Byte) aus dem Flash gelesen. Aktivierungen und Norm-Gewichte liegen im SRAM, Dense-Kern und Output-Head im PSRAM — [slvDev/esp32-ai README](https://raw.githubusercontent.com/slvDev/esp32-ai/main/README.md); Berichterstattung: [CNX Software, 3.8.2026](https://www.cnx-software.com/2026/08/03/28-9m-parameter-llm-runs-locally-on-esp32-s3-at-9-tokens-s/?amp=1&noamp=mobile), [The Register](https://theregister.com/edge-and-iot/2026/08/04/dev-proves-llms-will-run-on-anything-even-a-10-microcontroller/5283088)
- Ein Leitfaden von InsiderLLM (Okt. 2026) beschreibt, wie fünf Patches das esp32-ai-Modell von 94,7 auf 43,3 ms pro Token beschleunigten, also von 10,3 auf 22,6 Token/s. Engpass war das PSRAM — [InsiderLLM](https://insiderllm.com/guides/llm-on-microcontroller-esp32-s3/) (Sekundärquelle, nicht verifiziert)
- Ein dichtes 15M-Parameter-Stories-Modell läuft bare-metal auf dem ESP32-S3 mit ca. 2,96 Token/s; die INT8-Baseline lag bei 1,49 Token/s — [Hackster: NanoMind S3](https://www.hackster.io/6farsi/nanomind-s3-fully-dense-15-2m-param-llm-on-esp32-s3-73937f)
- Ein Transformer mit 64 Dimensionen und 4 Layern läuft auf dem normalen ESP32 ohne PSRAM komplett im SRAM, mit ca. 19–42 Token/s auf einem OLED — [Hackster: TinyTinyLM](https://www.hackster.io/aditya-ganeshgudi/tinytinylm-running-a-transformer-language-model-on-a-esp32-94a024)
- Circuit Digest vergleicht das 260K-Modell auf vier ESP32-Boards, mit den Gewichten im Flash — [Circuit Digest](https://circuitdigest.com/articles/running-260K-tiny-llm-on-esp32)
- Ausgangspunkt der Portierungen ist llama2.c — [karpathy/llama2.c](https://github.com/karpathy/llama2.c)

### Inferences
- Der Per-Layer-Embedding-Trick (große Tabelle im Flash, wenige Zeilen pro Token) passt gut zum ESP8266 mit ~1 MB memory-mapped Flash und ~35 KB Arena. Damit ließe sich die Parameterzahl erhöhen, ohne dass Rechenaufwand oder RAM-Bedarf proportional mitwachsen. Das ist eine Bewertung, kein Messwert.
- Für einen ESP8266-LLM fand ich keine öffentliche Referenz. UltraTiny wäre damit vermutlich ein Alleinstellungsmerkmal.

### Gaps
- Kein dokumentierter llama2.c- oder Char-RNN-Port auf dem ESP8266 gefunden.
- Keine verifizierten Qualitätsmetriken (Perplexität) der MCU-Ports.

## 2. Bild, Audio, Musik und Welt-Modelle auf MCUs

### Takeaway
2026 gab es einen Durchbruch bei Diffusion auf MCUs: Pico-Faces erzeugt 128×128-Gesichter auf dem RP2350 in ca. 4–20 s, und ein 0,17M-UNet malt 64×64-Bilder auf dem ESP32-S3 in ca. 3,2 s. Neurales TTS läuft auf dem ESP32-S3 schneller als Echtzeit (sanoTTS, 567K Parameter). Ein Welt-Modell mit Actor (TinyWorldformer, 26K–131K Parameter) läuft auf dem Pico 2 W. Für GANs, Musikgeneratoren und prozedurale AVAS-Sounds auf MCUs fand ich keine Belege.

### Cited Findings
**Bild**
- Pico-Faces ist ein latenter Rectified-Flow-Diffusion-Transformer mit ca. 2,5M Parametern plus kleinem Conv-Decoder. Auf der Alif Ensemble E8 (Cortex-M55 + Ethos-U85) braucht er ca. 78 ms pro 128×128-Bild — [Arm Learning Path](https://learn.arm.com/learning-paths/embedded-and-microcontrollers/generate-faces-alif-e8/); [Arm Community Blog](https://developer.arm.com/community/arm-community-blogs/b/ai-blog/posts/generative-ai-comes-to-embedded-powered-by-arm-ethos-u-npu) (nur Suchauszug, Seite nicht abrufbar)
- Auf dem RP2350 (Pico 2, 520 KB RAM) braucht das 4,02-MB-Modell ca. 10 s pro Bild bei 4 Sampling-Schritten und ca. 20 s bei 8 Schritten mit stärkerer CFG. Eine kleinere 2,57-MB-Variante braucht ca. 4,3 s — [Electronicsforu](https://www.electronicsforu.com/news/pico-faces-runs-a-4-mb-diffusion-model-on-rp2350); [Circuit Digest (2,9M Parameter, „$1-Chip“)](https://circuitdigest.com/news/he-trained-a-2-9m-parameter-ai-image-generation-model-ran-it-on-a-1-rp2350-chip-and-open-sourced-the-project); [Hackaday, 5.9.2026](https://hackaday.com/2026/09/05/running-generative-ai-on-an-rp2350/); [Adafruit: Pico-Faces on Fruit Jam](https://learn.adafruit.com/pico-faces-on-fruit-jam/overview). Autor ist cpldcpu (Tim).
- Gen-FID liegt on-device bei 53,8, die Float-Referenz bei 52,4. Den Unterschied erklärt die int8-Quantisierung — Suchauszug zu [Hackaday](https://hackaday.com/2026/09/05/running-generative-ai-on-an-rp2350/) / Projekt-Repo (nicht primär geprüft)
- Hinweis zu den Parameterzahlen: Arm nennt ca. 2,5M Parameter, Circuit Digest 2,9M. Wahrscheinlich sind unterschiedliche Varianten oder Zählweisen (mit oder ohne Decoder) gemeint.
- Auf dem ESP32-S3 (M5Stack CoreS3) malt ein unkonditionales Diffusion-UNet mit 0,17M Parametern 64×64-Schmetterlinge in ca. 3,2 s pro Bild bei ca. 210 KB Speicher — [HF: jmclean/esp32-diffusion](https://huggingface.co/jmclean/esp32-diffusion) (nur Suchauszug)
- Auf dem STM32N6570-DK (Cortex-M55 + Ethos-U55) läuft ein quantisiertes Diffusionsmodell mit ca. 3,36 MB für 64×64-Graustufenbilder — Suchauszug, Quelle: [OpenSourceForU](https://opensourceforu.com/2026/09/microcontrollers-now-run-a-diffusion-model-and-289m-llm/)

**Audio/Sprache**
- sanoTTS ist ein 567.008-Parameter-Graph von Phonem bis Wellenform. Er erzeugt 4,54 s Sprache in 1,02 s auf dem ESP32-S3 (0,22× Echtzeit), ohne NPU. Auf dem ESP32-C3 ohne FPU läuft derselbe C-Kern mit 5,72× Echtzeit, also langsamer als Echtzeit. Er nutzt einen int8-iSTFT-Decoder und ist von einem Piper/VITS-Lehrermodell destilliert — [arXiv 2608.21378](https://arxiv.org/pdf/2608.21378); [HF: ampixa/sanoTTS](https://huggingface.co/ampixa/sanoTTS). Die Parameterzahlen widersprechen sich: HF nennt 745K–1,8M, das README 294K–2,3M.
- RVTTS kombiniert ein BiGRU-Prosodiemodell mit einem FARGAN-artigen Vocoder oder einem gewichtslosen LPC-Vocoder und zielt auf RISC-V-MCUs — [hackaday.io RVTTS](https://hackaday.io/project/206668-rvtts-offline-neural-tts-for-risc-v-mcus)
- O'ido: Spracherkennung mit offenem Vokabular in Echtzeit auf einem 5-$-MCU ohne Beschleuniger — [arXiv 2610.13447](https://arxiv.org/pdf/2610.13447) (nur Titel geprüft)

**Welt-Modell / Simulator**
- TinyWorldformer ist ein Looped-Transformer als Welt-Modell. Er sagt den nächsten Frame und den Reward voraus und hat 26K–131K Parameter, dazu kommt ein Actor-Netz, beides auf dem Pi Pico 2 W (RP2350, 520 KB SRAM, 4 MB Flash). Es gibt fünf Spiele (Breakout, Flappy Bird, Doom-lite, Pac-Man lite, Pong). Pac-Man lite braucht 131K Parameter und 8,2M MACs pro Frame. Geschrieben ist es in no_std Rust mit Embassy, und der Agent lernt on-device weiter — [Electronicsforu](https://www.electronicsforu.com/news/tiny-ais-dream-up-games-for-raspberry-pi-pico-to-play); [AI Weekly](https://aiweekly.co/alerts/tinyworldformer-runs-world-model-and-actor-on-pi-pico-2-w)

### Inferences
- Ein Welt-Modell mit 26K–131K Parametern und ca. 8M MACs pro Schritt ist die einzige gefundene Nicht-Text-Generierung, deren Größe auch zum ESP8266 passen könnte (Gewichte int8 ≤ 131 KB, aus dem Flash lesbar). Ein Beispiel wäre ein „Verkehrs-/Ampel-Mini-Simulator“, der den nächsten Zustand träumt. Das ist eine Bewertung.
- Bilddiffusion und neurales TTS brauchen realistisch den ESP32-S3 oder RP2350: 210 KB bis 4 MB Gewichte, und auf dem C3 ohne FPU war TTS bereits langsamer als Echtzeit.
- AVAS-Klänge und Gongs lassen sich auf dem ESP8266 vermutlich eher klassisch-prozedural erzeugen (Oszillatoren/FM), parametriert von einem winzigen Netz (z. B. Geschwindigkeit → Klangparameter). Belege dafür habe ich nicht gefunden.

### Gaps
- Keine GAN- oder VAE-Bildgeneratoren auf MCUs gefunden.
- Keine neurale Musik- oder AVAS-Sound-Generierung auf MCUs gefunden.
- Primärquellen (Pico-Faces-Repo, HF-Modellkarte) waren in dieser Session nicht abrufbar.

## 3. Generative Modelle als Kompressoren und Prädiktoren (inkl. Zeitreihen-Forecaster)

### Takeaway
Vorhersage und verlustfreie Kompression sind äquivalent: Chinchilla 70B komprimiert Bilder und Audio besser als PNG und FLAC, und ts_zip/NNCP erreichen ca. 1,1–1,2 bpb auf enwik8. Das kleinste Foundation-Forecasting-Modell (Chronos-Bolt tiny, ~9M Parameter) ist noch zu groß für den ESP8266. MCU-Demos dazu fand ich nicht.

### Cited Findings
- Chinchilla 70B komprimiert ImageNet-Patches auf 43,4 % (PNG 58,5 %) und LibriSpeech auf 16,4 % (FLAC 30,3 %). Jeder Kompressor, auch gzip, lässt sich als bedingtes generatives Modell verwenden — [Delétang et al., „Language Modeling Is Compression“, ICLR 2024, arXiv 2309.10668](https://arxiv.org/abs/2309.10668)
- ts_zip nutzt RWKV 169M v4 in 8 Bit und erreicht ca. 1,106 bpb auf enwik8 und 1,142 bpb auf alice29.txt — [bellard.org/ts_zip](https://bellard.org/ts_zip/)
- NNCP (Transformer-XL, online trainiert) erreicht ca. 1,19 bpb auf enwik8. Auf kleinen Dateien wie alice29 kommt es wegen des Trainings-Overheads auf ca. 3,96 bpb und ist damit schlechter als gzip — [Nacrith, arXiv 2602.19626](https://arxiv.org/html/2602.19626v2); [bellard.org/nncp](https://bellard.org/nncp/)
- L3TC (RWKV) spart 48 % Bits gegenüber gzip, bei über 50× kleinerem Modell — [arXiv 2412.16642](https://arxiv.org/abs/2412.16642)
- Chronos-Bolt gibt es von tiny (9M) bis base (205M). Es basiert auf T5-efficient-tiny, arbeitet mit Patches und gibt Quantil-Prognosen aus. Laut Autoren ist es bis zu 250× schneller und 20× speichereffizienter als das ursprüngliche Chronos — [HF: amazon/chronos-bolt-tiny](https://huggingface.co/amazon/chronos-bolt-tiny) (Suchauszug)

### Inferences
- Für den PoC ergibt sich: Ein kleines, auf Mobilitätsdaten trainiertes Modell kann gleichzeitig Prognosen liefern, Telemetrie komprimieren (z. B. GPS-, Geschwindigkeits- und SoC-Logs per arithmetischer Codierung) und Anomalien erkennen (hohe Überraschung bzw. viele Bits). Das passt auf den ESP8266, wenn das Modell wie UltraTiny bei ≤1M Parametern bleibt. Bewertung.
- Chronos-Bolt tiny passt mit 9M Parametern (int8 ≈ 9 MB) nicht ins ESP8266-Flash-Fenster, möglicherweise aber auf den ESP32-S3 (8 MB PSRAM + Flash). Eine destillierte Variante wäre nötig. Bewertung.

### Gaps
- Keine Belege für TimesFM- oder Chronos-Destillate auf MCUs.
- Keine MCU-Demo eines LM-basierten Kompressors gefunden.

## 4. Generative Planer und Sequenzen (Fahrzyklen, Trajektorien, Routen)

### Takeaway
Fahrzyklen und Geschwindigkeitsprofile werden in der Forschung mit GANs, VAEs, autoregressiven Transformern und Diffusion erzeugt. Transformer gelten als stabiler als GANs. MCU-Implementierungen fand ich keine.

### Cited Findings
- Ein schwellengeführtes Multi-Objective-GAN erzeugt repräsentative synthetische Fahrzyklen (Geschwindigkeit über Zeit) mit weniger als 10 % relativer Abweichung — [research.tec.mx](https://research.tec.mx/vivo-tec/display/AcademicArticleSCO_85179122772) (Suchauszug)
- Ein Transformer-Diffusionsmodell mit kinematischen Constraints erzeugt bedingte Geschwindigkeitsprofile (Preprint 2026) — [arXiv 2602.05028](https://arxiv.org/pdf/2602.05028) (Suchauszug)
- Bei Kreisverkehr-Trajektorien trainierte ein autoregressiver Transformer stabiler und hielt physikalische Constraints besser ein als ein GAN — [PoliTo-Thesis](https://webthesis.biblio.polito.it/40495/1/tesi.pdf)
- Eine Chalmers-Thesis kombiniert TimeVAE mit einem Transformer-Encoder (PatchTST) für bedingte Automotive-Zeitreihen — [Chalmers ODR](https://odr.chalmers.se/bitstreams/141fb4df-7ee2-4993-99b7-38e353a413a5/download)
- Repräsentative Fahrzyklen per physikinformiertem RL — [arXiv 2506.07929](https://arxiv.org/pdf/2506.07929)
- Transfusor (Transformer + Diffusion) erzeugt Spurwechsel-Trajektorien — [arXiv 2308.14943](https://arxiv.org/pdf/2308.14943)
- In einem Survey zu GenAI-Tests autonomer Fahrsysteme nutzen 16 von 91 Studien GANs — [arXiv 2508.19882](https://arxiv.org/pdf/2508.19882)

### Inferences
- Ein Fahrzyklus ist eine diskretisierte Folge, z. B. Geschwindigkeit in 1-km/h-Klassen pro Sekunde, und damit strukturell dasselbe Problem wie Char-Level-Generierung. UltraTinys vorhandener Char-Transformer ließe sich deshalb fast unverändert auf Token wie „Geschwindigkeitsklasse“ oder „Haltestellen-ID“ umtrainieren und könnte auf dem ESP8266 Fahrzyklen, Fahrpläne oder Routen-Sequenzen „träumen“. Bewertung.

### Gaps
- Keine MCU-Beispiele für generative Planer oder Fahrzyklus-Generatoren.

## 5. Strukturierte Generierung (NL → Abfragesprache) und grammatik-beschränktes Decoding

### Takeaway
Grammatik-beschränktes Decoding macht kleine Modelle bei Tool-Calls und JSON zuverlässig. Die Belege reichen aber nur bis 0,5B Parameter, und eine MCU-Demo fand ich nicht.

### Cited Findings
- In einer IJCAI-2026-Studie über 11 On-Device-Modelle (0,5B–8B) ermöglichte constrained decoding verlässliches Tool-Calling und Schema-JSON. Kleinere Modelle kämpfen allerdings mit komplexen Grammatiken — [IJCAI 2026](https://www.ijcai.org/proceedings/2026/0267.pdf)
- Eine Tool-Call-Grammatik mit 1.106 Zuständen brauchte kompiliert ca. 3,4 MB; eine naive Token-Tabelle dafür hätte 824 MB gebraucht — [arXiv 2610.09139](https://arxiv.org/pdf/2610.09139)
- Bei Bash-Generierung mit 13 kleinen LMs stieg die Pass-Rate mit Grammatik-Constraint von 62,5 % auf 75,2 % — [NVIDIA Developer Blog](https://developer.nvidia.com/blog/improving-bash-generation-in-small-language-models-with-grammar-constrained-decoding/)
- Grammar Pruning reduziert Halluzinationen und Decodierzeit und ist für Edge-AI gedacht — [EMNLP 2025](https://aclanthology.org/anthology-files/pdf/emnlp/2025.emnlp-main.858.pdf)

### Inferences
- Bei Char-Level-Modellen und einer kleinen Abfragesprache (z. B. `ROUTE(von=…, nach=…, zeit=…)` mit festem Haltestellen-Vokabular) ist die Grammatik ein winziger Automat. Die Maske kostet pro Schritt nur wenige Vergleiche und passt auch in 35 KB RAM. Das Modell muss dann nur noch zwischen gültigen Zeichen wählen, und die Ausgabe ist garantiert parsebar. Ein Beispiel: „Wie komme ich zum Bahnhof?“ → `R(HBF)`. Bewertung.

### Gaps
- Keine veröffentlichte grammatik-beschränkte Generierung auf MCUs; kleinste belegte Modelle haben 0,5B Parameter.

## 6. Keyword-Spotting plus generative Antwort (Sprache rein, Text/Sprache raus) auf dem ESP32

### Takeaway
Auf dem ESP32-S3 sind Wake-Word und 200 Offline-Kommandos (ESP-SR) Standard. Offline-TTS gibt es in ESP-SR nur auf Chinesisch, neurales TTS ist aber inzwischen auf dem S3 schneller als Echtzeit möglich (sanoTTS). Eine durchgehend lokale Pipeline mit LLM ist nur als einzelnes Projekt ohne Benchmarks belegt (Ivy AI). Die meisten Projekte (Xiaozhi) lagern LLM und TTS in die Cloud aus.

### Cited Findings
- ESP-SR besteht aus AFE, WakeNet, MultiNet und Sprachsynthese. Empfohlen sind ESP32-S3 und ESP32-P4; neue Algorithmen unterstützen den klassischen ESP32 nicht mehr — [ESP-SR README](https://raw.githubusercontent.com/espressif/esp-sr/HEAD/README.md)
- MultiNet erkennt bis zu 200 Kommandos (CN/EN, Modelle mn5q8/mn6/mn7) und läuft nur nach WakeNet. Andere Quellen nennen 300 — [Espressif Docs Command Word (S3)](https://docs.espressif.com/projects/esp-sr/en/latest/esp32s3/speech_command_recognition/README.html); [ESP-Skainet](https://www.espressif.com/products/software/esp-skainet/overview)
- Die Sprachsynthese in ESP-SR unterstützt nur Chinesisch — [ESP-SR PDF](https://docs.espressif.com/projects/esp-sr/en/latest/esp32/esp-sr-en-master-esp32.pdf)
- Ivy AI (esp_ai) gibt an, ASR, lokales LLM und TTS vollständig auf einem ESP32-S3 für 20 $ auszuführen; Benchmarks oder Modellgrößen habe ich nicht gefunden — [OpenSourceForU, Okt. 2026](https://www.opensourceforu.com/2026/10/open-source-voice-ai-runs-entirely-on-esp32-s3/)
- Bei Xiaozhi-basierten Assistenten laufen Wake-Word und Audio lokal, STT, LLM und TTS auf einem Server — [DEV Community](https://dev.to/david_thomas/building-a-diy-esp32-s3-ai-voice-assistant-with-xiaozhi-mcp-2jjp)
- microWakeWord läuft auf dem ESP32-S3-BOX-3 — [Home Assistant Blog](https://home-assistant.io/blog/2024/02/21/voice-chapter-6)
- Ein ESP32-S3-Erinnerungsgerät hält 40 vorgerenderte Phrasen im Flash und nutzt eine kleine On-Device-TTS — [Elektor](https://www.elektormagazine.com/labs/an-esp32-s3-voice-reminder-device-that-keeps-working-offline/)
- Mit Edge Impulse lassen sich eigene Wake-Words und Kommandos offline auf dem ESP32 trainieren — [Hackster](https://www.hackster.io/ElectroScopeArchive/offline-esp32-voice-recognition-with-edge-impulse-fc93c9)
- Espressifs LLM-Lösungsübersicht — [ESP Techpedia](https://docs.espressif.com/projects/esp-techpedia/en/latest/esp-friends/solution-introduction/ai/llm-solution.html)

### Inferences
- Der ESP8266 hat kein I2S-Mikrofon-Ökosystem und zu wenig RAM für AFE und WakeNet. Sprache rein ist damit praktisch nur auf dem ESP32-S3 machbar. Auf dem S3 wäre die Kette MultiNet-Kommando → Slot → kleines generatives Modell (Text) → sanoTTS (Sprache) plausibel. Bewertung.

### Gaps
- Keine Messwerte für eine vollständig lokale Kette aus KWS, LLM und TTS; Ivy AI ist nicht verifiziert.
- Kein deutsches Offline-TTS für den ESP32 gefunden. sanoTTS hat einen Piper-Lehrer, und Piper hat deutsche Stimmen, aber eine deutsche sanoTTS-Variante habe ich nicht belegt.

## 7. Einordnung ESP8266 vs. ESP32-S3 und Empfehlung: 4–6 Fähigkeiten für einen eindrucksvollen Mobility-PoC

### Takeaway
Die stärksten günstigen Demos verbinden UltraTinys vorhandene Sequenz-Engine mit Mobilitäts-Token: Fahrzyklen oder Fahrpläne träumen, Grammatik-gesicherte Routen-Befehle, Vorhersage plus Kompression plus Anomalie aus einem Modell, und einen Mini-Verkehrssimulator als Welt-Modell. Diese vier passen auf den ESP8266. Sprach-Ein/Ausgabe und Bildgenerierung brauchen den ESP32-S3 oder RP2350.

### Cited Findings (Größenanker, siehe oben)
- 260K-LLM ≈ 1 MB, 17–33 Token/s auf dem S3 — [jstephencorey/esp32-llm](https://github.com/jstephencorey/esp32-llm), [doryiii/esp32-llm](https://github.com/doryiii/esp32-llm)
- Welt-Modell mit 26K–131K Parametern auf dem RP2350 — [Electronicsforu](https://www.electronicsforu.com/news/tiny-ais-dream-up-games-for-raspberry-pi-pico-to-play)
- Diffusion mit 0,17M Parametern, ~210 KB, 3,2 s pro Bild auf dem S3 — [HF jmclean/esp32-diffusion](https://huggingface.co/jmclean/esp32-diffusion)
- TTS mit 567K Parametern, 0,22× Echtzeit auf dem S3 — [arXiv 2608.21378](https://arxiv.org/pdf/2608.21378)
- LM = Kompressor — [arXiv 2309.10668](https://arxiv.org/abs/2309.10668)

### Inferences (Bewertung, nicht belegt)
| # | Fähigkeit | Mobility-Demo | Board | Begründung |
|---|---|---|---|---|
| 1 | **Fahrzyklus- bzw. Fahrprofil-Generator** | Knopfdruck erzeugt einen realistischen Stadt-, Überland- oder Bus-Fahrzyklus (Geschwindigkeit pro Sekunde, Haltestellen). Die Ausgabe läuft als Kurve über Serial/Plot, optional konditioniert („Berufsverkehr“, „Regen“) | ESP8266 | Gleiche Architektur wie der Char-Transformer, nur ein anderes Vokabular. Bei ~5 Token/s entstehen 60 s Zyklus in ~12 s, bei Token im 5-Sekunden-Raster entsprechend schneller |
| 2 | **NL → strukturierter Routen- oder Fahrplan-Befehl mit Grammatikmaske** | „Wie komme ich zum Hbf?“ → `R(HBF,ab=jetzt)` → Lookup im Flash-Fahrplan → Antwort | ESP8266 | Garantiert gültige Ausgabe, und die Maske kostet nur wenige Byte RAM. Zeigt „generativ, aber kontrolliert“ |
| 3 | **Ein Modell für Vorhersage, Kompression und Anomalie** | Live-Telemetrie (Geschwindigkeit, SoC, Haltezeiten): Prognose der nächsten Minuten, verlustfreie Kompression per arithmetischer Codierung (z. B. „3× kleiner als gzip“), Alarm bei hoher Überraschung | ESP8266 | Direkte Anwendung von „Language Modeling Is Compression“; ein eindrucksvoller Datenökonomie-Effekt |
| 4 | **Mini-Welt-Modell / Verkehrssimulator** | Das Netz „träumt“ den nächsten Zustand einer Kreuzung oder Ampel-Welle oder einer Ladesäulen-Belegung und simuliert so ohne Physik-Engine; optional plant ein Actor die Ampelphasen | ESP8266 (≤131K Parameter), komfortabel auf RP2350/S3 | TinyWorldformer zeigt die Größenordnung auf dem RP2350 |
| 5 | **Sprach-Durchsage-Generator** | Wake-Word „Hallo Bus“ + Kommando → generierter Ansagetext → neurales TTS („Nächster Halt …, Anschluss an …“) | ESP32-S3 | ESP-SR + sanoTTS. Deutsches TTS und eine vollständig lokale Kette sind nicht belegt, also ein Risiko |
| 6 | **Generatives Pixel-Piktogramm oder Haltestellen-Icon** | Diffusionsmodell malt 64×64-Icons oder Szenen auf ein kleines Display | ESP32-S3/RP2350 | Großer Wow-Effekt, aber geringer Mobilitätsnutzen; nur als Show-Element |

- AVAS-/Gong-Sounds: eher prozedurale Synthese, deren Parameter ein winziges Netz erzeugt. Machbar auf dem ESP8266 per PWM/I2S-DAC, aber ich fand keine Belege für neurale AVAS-Generierung auf MCUs.

### Gaps
- Keine Quelle für AVAS- oder Musik-Generierung auf MCUs.
- Keine der vier ESP8266-Empfehlungen hat ein öffentliches MCU-Vorbild. Sie sind Extrapolationen aus UltraTinys Messwerten und den oben genannten Größenankern.
