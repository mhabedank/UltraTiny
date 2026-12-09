# Tiny text-generating LMs on microcontrollers: what they do well, what resonates, and what mobility text is realistic for UltraTiny

Method note: research was done on 2026-12-09. In this session WebFetch could not reach arxiv.org, hackaday.com, theregister.com or cnx-software.com (DNS blocked by the session's network allowlist), so every finding below comes from web search result snippets and summaries, not full-page reads. Figures should be spot-checked against the primary page before they are quoted publicly. Lines marked **[Assessment]** are my own judgement, not sourced facts.

## 1. Public tiny-LLM-on-MCU projects: size, speed, quality, domain, reception

### Takeaway
Nearly every public MCU LLM demo runs Karpathy's llama2.c or a derivative, with a TinyStories-trained model (260K up to 28.9M parameters) on an ESP32-S3 with PSRAM, at roughly 3 to 30 tok/s. The text domain is almost always children's stories. The demos that spread had one striking "LLM on absurdly small or cheap or old hardware" headline (a $10 chip, Windows 98, Commodore 64) and a clear number (tok/s, parameter count, price). Output quality was rarely the point of the coverage. UltraTiny's ESP8266 (~35 KB RAM, no FPU, no PSRAM) is far below all of these. The ESP32 260K port alone is said to need about 1 MB of RAM.

### Cited Findings
- **DaveBben esp32-llm (2024):** ran llama2.c with the 260K-parameter TinyLlamas checkpoint (trained on TinyStories) on an ESP32-S3. Hackaday covered it and noted that even this small model needs at least 1 MB of RAM. — [Hackaday 2024-09-07](https://hackaday.com/2024/09/07/large-language-models-on-small-computers/); [CircuitDigest](https://circuitdigest.com/articles/running-260K-tiny-llm-on-esp32); [Hackster "Microcontrollers Telling Micro Stories"](https://www.hackster.io/news/microcontrollers-telling-micro-stories-0ff88720278c)
- **stories260K architecture:** dim 64, 5 layers, 8 heads, 4 KV heads, 512-token context, validation loss about 1.297. — [karpathy/tinyllamas stories260K readme](https://huggingface.co/karpathy/tinyllamas/blob/main/stories260K/readme.md); [karpathy/llama2.c](https://github.com/karpathy/llama2.c)
- **ESP32-S3 port speeds for 260K (all self-reported):** jstephencorey fork about 19.13 tok/s using both cores and ESP-DSP SIMD dot products ([GitHub](https://github.com/jstephencorey/esp32-llm)). eric-humane fork about 32.83 tok/s ([GitHub](https://github.com/eric-humane/esp32-llm)). doryiii fork runs INT8 and F32. Its author noted the matmul is memory-bandwidth-bound, so the second core did not help ([GitHub](https://github.com/doryiii/esp32-llm)). One port reports about 30 tok/s with f32 260K. — via search summary of [hackaday tag llama-2c](https://hackaday.com/tag/llama-2c)
- **NanoMind-S3:** bare-metal stories15M (15.2M params, fully dense) on an ESP32-S3 at about 2.96 tok/s, with an INT8 baseline of 1.49 tok/s. — [Hackster project](https://www.hackster.io/6farsi/nanomind-s3-fully-dense-15-2m-param-llm-on-esp32-s3-73937f)
- **TinyTinyLM:** a transformer of about 180K parameters on a plain ESP32 without PSRAM, about 19–42 tok/s. — [Hackster project](https://www.hackster.io/aditya-ganeshgudi/tinytinylm-running-a-transformer-language-model-on-a-esp32-94a024)
- **slvDev esp32-ai (Aug 2026), the biggest recent wave:**
  - Model: 28.9M parameters stored, of which about 25M sit in a flash lookup table, using Per-Layer Embeddings borrowed from Google Gemma 3n. Speed is 9.88 tok/s end to end on a $8–10 ESP32-S3. — [README](https://raw.githubusercontent.com/slvDev/esp32-ai/main/README.md); [GitHub](https://github.com/slvDev/esp32-ai)
  - Memory: weights shrank from about 60 MB to 14.9 MB. — via search summary of [The Register 2026-08-04](https://theregister.com/edge-and-iot/2026/08/04/dev-proves-llms-will-run-on-anything-even-a-10-microcontroller/5283088)
  - Limits: trained on TinyStories. It writes short stories but does not answer questions or write code. The author attributes this to a "reasoning" core of only about 4M parameters. — [The Register](https://www.theregister.com/a/5283088) (via search summary)
  - Press: Tom's Hardware ([article](https://www.tomshardware.com/tech-industry/artificial-intelligence/ai-developer-runs-28-9-million-parameter-model-on-usd10-esp32-s3-microcontroller-uses-googles-per-layer-embeddings-technique-stores-table-on-16mb-flash-memory)), TechRadar ("The next age of LLMs?…", [article](https://www.techradar.com/au/pro/the-next-age-of-llms-dev-gets-a-small-llm-running-at-10-tokens-a-second-locally-on-a-usd10-microcontroller)), CNX Software ("about 9 tok/s", [article](https://cnx-software.com/2026/08/03/28-9m-parameter-llm-runs-locally-on-esp32-s3-at-9-tokens-s)), Hackster ([article](https://hackster.io/news/running-a-28-9m-parameter-llm-on-an-8-microcontroller-173f1f370708)), CircuitDigest ([article](https://circuitdigest.com/news/esp32-s3-runs-a-289-million-parameter-llm-borrowing-a-memory-trick-from-googles-gemma)), dev.to ([post 1](https://dev.to/tekmag/esp32-ai-running-a-289m-parameter-llm-on-an-8-microcontroller-nd2), [post 2](https://dev.to/breachprotocol/an-8-microcontroller-now-runs-a-289-million-parameter-language-model-bb6)), Habr ([article](https://habr.com/ru/articles/1064114/))
  - Third-party reproduction: InsiderLLM reports a later optimization reaching 22.6 tok/s. This was not confirmed by the original author. — [InsiderLLM](https://insiderllm.com/guides/llm-on-microcontroller-esp32-s3/)
  - Hacker News: a mirror shows 253 points and 65 comments. Another source says about 270 points, and one writeup says it reached the HN front page. — [prismix.dev HN mirror](https://prismix.dev/news/0c8bd8e44146) (aggregator, so counts are approximate)
  - Main HN pushback, per that writeup: for about the same money you can buy a Linux SBC with more RAM and an NPU. — [prismix.dev](https://prismix.dev/news/0c8bd8e44146)
  - Video: reportedly shown on the Better Stack YouTube channel. I found no view count. — via search summary of The Register
- **EXO Labs, Llama 2 on Windows 98 (Jan 2025):** Pentium II 350 MHz with 128 MB RAM. The 260K model ran at 39.31 tok/s and the 15M model at about 1.03 tok/s. It spread after a social-media video and got wide press. — [Tom's Hardware](https://www.tomshardware.com/tech-industry/artificial-intelligence/ai-language-model-runs-on-a-windows-98-system-with-pentium-ii-and-128mb-of-ram-open-source-ai-flagbearers-demonstrate-llama-2-llm-in-extreme-conditions); [PC Gamer](https://pcgamer.com/hardware/blasting-ai-into-the-past-modders-get-llama-2-working-on-windows-98-machine); [Hackaday](https://hackaday.com/2025/01/13/modern-ai-on-vintage-hardware-llama-2-runs-on-windows-98); [TechSpot](https://www.techspot.com/news/106136-llama-language-model-tamed-ancient-windows-98-computer.html); German coverage in [PCGH](https://www.pcgameshardware.de/Kuenstliche-Intelligenz-Hardware-279517/News/Llama-Windows-98-LLM-Extrembedingungen-1462624/) and [t3n](https://t3n.de/news/?p=1667829)
  - Caveat: the widely shared 0.0093 tok/s figure for Llama 3.2 1B was not a full end-to-end run on that PC. — via search summary of [PC Gamer](https://www.pcgamer.com/software/ai/forget-megabucks-nvidia-gpus-apparently-all-you-need-to-run-an-llm-is-a-pentium-ii-cpu-from-1997)
- **Commodore 64:**
  - Llama2.c64 (Maciej Witkowiak) got Hackaday coverage titled "LLM Ported To The C64, Kinda". — [Hackaday 2025-05-03](https://hackaday.com:443/2025/05/03/llm-ported-to-the-c64-kinda); [GitHub ytmytm/llama2.c64](https://github.com/ytmytm/llama2.c64)
  - "Soul Player C64" (Apr 2026): a 2-layer transformer with about 25,000 parameters in 6502 assembly on a 1 MHz machine, at about 60 seconds per token. It was posted on HN, where a commenter noted the repo had no 6502 code. — [aitoolly summary](https://aitoolly.com/ai-news/article/2026-04-21-soul-player-c64-implementing-a-real-25000-parameter-transformer-on-a-1-mhz-commodore-64); [HN mirror](https://hn.nuxt.dev/item/47839645)
  - Both are aggregator sources, so treat them with caution.
- **RP2040:** I found no clean llama2.c port of stories260K to a plain Raspberry Pi Pico. Related work:
  - A llama-style TinyStories model on Vicharak Shrike-Lite (RP2040 plus FPGA), streaming output over USB serial. — [HF model card](https://huggingface.co/weights-and-wires/vicharak-micro-llama)
  - Undocumented RP2040 TinyStories checkpoints. — [HF ThomasTheMaker/rp2040-tinystory](https://huggingface.co/ThomasTheMaker/rp2040-tinystory/tree/main)
- **Arduino Uno / ATmega:** I found no viral transformer-LM demo on an ATmega-class chip (search returned nothing specific).

### Inferences
- **[Assessment]** No public demo I found runs a transformer LM on an ESP8266-class chip with about 35 KB of usable RAM. The closest are TinyTinyLM (ESP32 without PSRAM, ~180K params) and the C64 work (25K params, unusably slow). "0.6M params on an ESP8266 at 5 char/s" is therefore a credible "smallest or cheapest hardware" claim. Prior-art checks should still look for ESP8266 or ATtiny char-RNN demos, which I could not rule out.
- **[Assessment]** What made demos resonate:
  - one absurd contrast, given as a number in the headline ($10, 1997 PC, 1 MHz, 128 MB)
  - a borrowed "big AI" technique (Gemma PLE) that gives the story a hook
  - an open MIT repo
  - a short video of text streaming
  - Output usefulness was secondary. The press repeated "it only writes kids' stories" as a caveat, not a dealbreaker.
- **[Assessment]** The recurring HN criticism ("buy a Linux SBC instead" for slvDev; "no actual code" for the C64 project) suggests that credibility (code, reproducibility, honest limits) protects reception.
- **[Assessment]** At 5 char/s, a 100-character sentence takes about 20 s. That suits a video or live demo where text "types itself", but not interactive Q&A.

### Gaps
- No YouTube view counts, LinkedIn engagement or exact HN thread IDs could be verified (fetch was blocked and search did not surface them).
- Exact sample outputs of the ESP32 260K demos were not retrieved.

## 2. Quality levers for very small text models (<1M params)

### Takeaway
The strongest evidence-backed lever is a narrow domain with a controlled vocabulary. TinyStories shows models under 10M parameters reaching near-perfect grammar. Grammar emerges before consistency, and consistency appeared when hidden size went from 64 to 128, which is UltraTiny's width. Decoding choices matter. Greedy decoding and beam search cause repetition, while high-temperature sampling causes incoherence, so truncated sampling (nucleus or top-p) or constrained decoding is the standard compromise. For facts, separating "what to say" (looked up) from "how to say it" (generated) is the best-supported way to keep numbers and names correct.

### Cited Findings
- **TinyStories (Eldan and Li, 2023):** a synthetic GPT-3.5/4-generated story corpus using words a typical 3–4-year-old understands. It enables models under 10M parameters to produce fluent, consistent stories with almost perfect grammar, whereas 125M-parameter GPT-Neo or GPT-2 small trained on general text "rarely generate coherent and consistent English text beyond a few words". — [arXiv 2305.07759](https://arxiv.org/abs/2305.07759); [Microsoft Research](https://www.microsoft.com/en-us/research/?p=973236)
- **Order of emergence in TinyStories:** grammar is mastered by relatively small models and plateaus early. Consistency and creativity emerge only at larger sizes. Consistency with the story's opening emerges when the hidden size grows from 64 to 128. The largest model (~80M) reaches near-perfect grammar and consistency but stays well short of GPT-4 on creativity. — [ar5iv 2305.07759](https://ar5iv.labs.arxiv.org/html/2305.07759) (via search summary)
- **TinyStories released checkpoints:** 1M, 3M, 9M, 28M and 33M, plus 1-layer and 2-layer variants. Evaluation used GPT-4 as a "teacher" grading grammar, creativity and consistency. — [HF papers page](https://huggingface.co:443/papers/2305.07759)
- **Counterpoint:** a 2025 paper argues that readability or simplicity is not the factor that makes small models coherent. It points to other properties of the data, presumably lexical and structural regularity. — [arXiv 2510.13915](https://arxiv.org/html/2510.13915v1)
- **Decoding (Holtzman et al., ICLR 2020):**
  - Maximization decoding (greedy or beam search) produces "bland and strangely repetitive" text, even with GPT-2 Large. Top-k and maximization lead to copious repetition, while pure sampling with or without temperature tends to incoherence.
  - Nucleus (top-p) sampling can match reference perplexity by tuning p. — [arXiv 1904.09751](https://arxiv.org/abs/1904.09751)
- **Repetition rate (Welleck et al., unlikelihood training):** greedy continuations of an MLE-trained Transformer LM repeat about 43% of n-grams, against 0.5% for humans. Decoding fixes do not repair poor token probabilities. — [arXiv 1908.04319](https://arxiv.org/pdf/1908.04319)
- **Facts versus wording, templates versus neural:**
  - Symbolic and template systems make fewer semantic errors, per a 2024 INLG comparison of 15 systems. — [INLG 2024](https://aclanthology.org/2024.inlg-main.47.pdf)
  - Templates guarantee faithfulness at the cost of fluency and rigidity. TempLM distils an LM into templates to get both. — [TempLM, arXiv 2205.11055](https://arxiv.org/pdf/2205.11055)
  - Delexicalisation (placeholders for slot values, filled after generation) gives robustness to unseen slot values. — [arXiv 2004.02077](https://arxiv.org/pdf/2004.02077)
- **Data quality:** cleaning E2E training data improved semantic correctness by up to 97% while keeping fluency. — [Dušek et al. 2019, via search summary, ACL W19-8639 area](https://aclanthology.org/W19-8639.pdf) (attribution uncertain: the snippet came from the E2E search results, and the cleaned-E2E paper is Dušek, Howcroft and Rieser, INLG 2019)

### Inferences
- **[Assessment]** For UltraTiny (0.6M parameters, width 128, char-level), TinyStories suggests grammar is achievable and local consistency is borderline. That matches the current design: the fact table carries content, and the model carries surface form.
- **[Assessment]** Character-level modelling avoids a large embedding table and keeps vocabulary tiny, which suits 35 KB of RAM. Its costs are about 4–5× more steps per word and a short effective context (104 chars is about 15 German words), so cross-sentence consistency will be weak. The roadmap items (minGRU, n-gram memory) address exactly this. I did not find a direct char-versus-subword comparison at under 1M parameters (see Gaps).
- **[Assessment]** The most effective levers for a demo, in order:
  1. A very narrow, regular domain corpus (one text type, few hundred word types).
  2. Delexicalised slots or a copy mechanism for every number, time, line, platform and place name, so the model never generates digits freely.
  3. Constrained decoding (allowed-character masks inside slots; a forced sentence end).
  4. Low temperature or top-p plus a repetition penalty.
  5. Short outputs (one or two sentences).

### Gaps
- No peer-reviewed char-level versus subword comparison specifically below 1M parameters was found.
- No study of constrained or grammar-guided decoding for under-1M models was found in this pass.

## 3. Data-to-text: what record-to-sentence tasks are learnable by tiny models

### Takeaway
Classic data-to-text tasks have exactly the shape UltraTiny's mobility pivot needs:
- restaurant meaning representations to one or two sentences (E2E)
- triples to sentences (WebNLG)
- numeric weather data to forecast text (SumTime)

Hallucination and omission are the dominant neural errors. Copy mechanisms, delexicalisation, clean data and template hybrids are the established mitigations. Long multi-record documents (RotoWire) are much harder. Short, formulaic, single-record texts with a narrow vocabulary are the realistic target. SumTime shows that formulaic forecast text, done well, can even be preferred by users over human-written text.

### Cited Findings
- **E2E NLG Challenge (2018):** 62 systems from 17 institutions, mostly seq2seq, plus grammar- and template-based systems. — [Findings, arXiv 1810.01170](https://arxiv.org/pdf/1810.01170); [Dušek et al. 2019 evaluation, arXiv 1901.07931](https://arxiv.org/pdf/1901.07931)
- **Strong E2E entries:** HARV was a lexicalised seq2seq model with a copy mechanism, coverage-penalty reranking and diverse ensembling. The winner, Slug, was seq2seq-based. Vanilla seq2seq often fails to express the input meaning without strong semantic control during decoding. — [arXiv 1901.07931](https://arxiv.org/pdf/1901.07931)
- **Error types on cleaned E2E:** the most common error was omission rather than hallucination. — via search summary (cleaned-E2E work, [ACL W19-8639](https://aclanthology.org/W19-8639.pdf))
- **SPOR (2024):** all tested models, LLMs included, fail to reach high correct-copy rates on both WebNLG and E2E. Omissions and hallucinations are prevalent, and models show weak learnability of copy rules. — [arXiv 2405.10650](https://arxiv.org/pdf/2405.10650)
- **Template versus neural (Charles University lecture slides, not peer-reviewed):** a template system had zero hallucination and omission but lower BLEU (37.18 WebNLG, 24.19 E2E). An older neural system hallucinated in about 20% of WebNLG examples, and a three-stage template-plus-neural hybrid cut this to about 15%. — [ÚFAL slides](https://ufal.mff.cuni.cz/~odusek/2023/docs/PIS-neural_d2t.pdf)
- **RotoWire (Wiseman, Shieber, Rush, EMNLP 2017):**
  - Dataset: NBA box scores paired with game summaries. BLEU is inadequate, so the authors propose extractive (information-extraction-based) evaluation of the facts mentioned, which reveals significant fidelity problems hidden by standard metrics. — [ACL D17-1239](https://aclanthology.org/D17-1239/); [arXiv 1707.08052](https://arxiv.org/pdf/1707.08052)
  - Follow-up: RotoWire-FG found ungrounded content even in the human reference summaries. — via search summary, [ACL W19-8639](https://aclanthology.org/W19-8639.pdf)
- **SumTime weather (Reiter, Sripada et al.):**
  - Data: SUMTIME-METEO is a parallel corpus of 1045 forecasts from five forecasters with their numeric inputs. — [Sripada et al., Lancaster CL2003](https://ucrel.lancs.ac.uk/publications/cl2003/papers/sripada.pdf); [arXiv 1106.5264](https://arxiv.org/pdf/1106.5264)
  - System: a rule-based system informed by corpus analysis. — [IJCAI 2005 post-editing evaluation](https://ijcai.org/proceedings/2005/297)
  - Evaluation: SUMTIME-MOUSAM marine forecasts were evaluated via post-edits of 2728 forecasts (Jun–Aug 2003). — [IJCAI 2005](https://ijcai.org/proceedings/2005/297)
  - Reception: forecast users reportedly preferred SumTime texts to human-written ones, partly for word choice. — via search summary ([Reiter et al. word-choice paper, ACL E06/W05 area](https://preview.aclanthology.org/fix_video/W05-1615.pdf))
  - Benchmark use: SumTime became a benchmark. Belz and Kow compared ten systems on it ([ACL W09-0603](https://preview.aclanthology.org/fix_video/W09-0603.pdf)), and Angeli et al. 2010 used it with BLEU and human evaluation ([Stanford EMNLP 2010](https://nlp.stanford.edu/~angeli/papers/2010-emnlp-generation.pdf)).

### Inferences
- **[Assessment]** Learnable at about 0.6M parameters, char-level:
  - single-record, slot-heavy sentences with three to six attributes, in the shape of E2E or SumTime: "Die S3 nach Bad Cannstatt fährt heute von Gleis 2, etwa 5 Minutes später."
  - plus a few connective variants (Grund, Alternative)
  - Every value should be copied from the record or inserted as a delexicalised slot, never generated.
- **[Assessment]** Not learnable reliably: multi-record summaries in the RotoWire style (aggregating several trains or disruptions, comparisons), which fail even for large neural models.
- **[Assessment]** For demo credibility, a RotoWire-style "extractive check" is worth doing: parse the generated sentence and verify every number and name against the record. "Fact check: 100% of values match the record" is a strong, honest message.

### Gaps
- No published data-to-text results specifically for under-1M-parameter or char-level models were found. Most E2E systems were larger seq2seq models.
- No German mobility data-to-text corpus was found in this pass. Searches for VDV/DB announcement text corpora were not run within the budget.

## 4. Failure modes to avoid in a demo and realistic mobility text forms

### Takeaway
The failure modes that will be noticed are:
- loops and repetition, which is the classic tiny-model and greedy-decoding failure
- invented or garbled numbers and times
- omitted facts, which is the most common data-to-text error
- grammatical breakage at German inflection and agreement points
- drift beyond about one sentence, because of the 104-character context

**[Assessment]** At 0.6M parameters and about 5 char/s, these forms are realistic:
- short announcements ("Durchsage") and status explanations: one or two sentences generated from a record
- short one-sentence dialog answers to fixed question types

These forms are poor bets:
- open narration, which works TinyStories-style but is off-message for mobility facts
- multi-item summaries
- free-form dialog

### Cited Findings
- **Repetition:** maximization decoding causes degenerate repetition, and pure sampling causes incoherence. — [Holtzman et al.](https://arxiv.org/abs/1904.09751)
- **Repetition rate:** greedy-decoding n-gram repetition is about 43%, against about 0.5% for humans. — [Welleck et al.](https://arxiv.org/pdf/1908.04319)
- **Omission and hallucination:** these dominate the errors in data-to-text, and copying is hard even for LLMs. — [SPOR](https://arxiv.org/pdf/2405.10650); [E2E evaluation](https://arxiv.org/pdf/1901.07931)
- **Grammar is the first capability to appear:** grammar comes first, consistency needs width of at least 128, and creativity comes last. — [TinyStories](https://ar5iv.labs.arxiv.org/html/2305.07759)
- **Precedent for scope limits:** small MCU models write stories but cannot answer questions. Press reported this as a limitation. — [The Register via search](https://www.theregister.com/a/5283088)
- **Precedent for formulaic text quality:** in a formulaic domain, generated forecasts can be preferred over human text. — [SumTime, IJCAI 2005](https://ijcai.org/proceedings/2005/297)

### Inferences
- **[Assessment]** Mobility text forms, ranked by fit at this size and speed:
  1. **Announcement or Durchsage (best fit):** a highly formulaic genre with closed vocabulary (Gleis, Abfahrt, Verspätung, Ersatzverkehr) and slot-dense content. It maps directly onto the E2E/SumTime pattern. It is about 60–120 characters, so 12–24 s at 5 char/s, which reads like a live display or announcer. The demo hook could be "the chip writes the station announcement".
  2. **Short explanation or reason ("Warum?"):** for example, "Wegen einer Signalstörung zwischen A und B fallen Züge aus." This is feasible if the reasons are a closed set from the fact table. The model only verbalises them.
  3. **One-sentence dialog answer:** for example, "Wann fährt die nächste Bahn nach X?" mapped to a lookup and then one generated sentence. This is feasible if the question is classified into a few intents by non-LM code. Free-form dialog is not realistic, and 20 s latency per answer must be framed as part of the charm.
  4. **Summary of several disruptions:** risky. Aggregation and omission are the hard part of data-to-text even for big models, and the 104-character context cannot hold several records. Avoid this, or reduce it to "n Störungen, wichtigste: …" with the counts computed in code.
  5. **Narration (TinyStories-like "a day of a tram"):** this is where tiny models are most fluent, but it is fiction and conflicts with the "facts are looked up" message. Use it only as a playful side mode.
- **[Assessment]** Presentation lessons from the viral demos:
  - Lead with one contrast number, for example "35 KB RAM, €3 chip, no internet".
  - Show text streaming character by character on a small display.
  - State limits honestly: "writes announcements, doesn't chat".
  - Publish code and a reproducible benchmark.
  - Make the copy-or-lookup architecture the novelty: "facts can't be hallucinated because they are looked up; the model only writes the sentence". This also pre-empts the main HN criticism.
- **[Assessment]** Demo guardrails:
  - Mask digits in free generation.
  - Fill all numbers and names via slots.
  - Use low temperature or top-p plus a repetition penalty and a hard maximum length.
  - Force the sentence end.
  - Check the output against the record before display, then regenerate or fall back to a template on mismatch.
  - Curate the input records so German case forms needed after prepositions (for example "nach"/"in" + place names) appear in the training data.

### Gaps
- No public tiny-LM mobility or transit demo was found for comparison.
- No evidence was found on how German morphology affects char-level models under 1M parameters specifically.
- Public reception figures (YouTube views, LinkedIn) for any MCU LLM demo remain unverified.
