# Concept: Flash-N-Gramm-Gedächtnis mit Mischer

- **Slug**: flash-ngramm-mischer
- **Created**: 2026-12-08
- **Recommended option**: A — Messversuch im Kern-Labor (Spec 011), Spec 013 erst nach Ergebnis

## Options

### Option A — Messversuch im Kern-Labor, Gate für Spec 013
- **Sketch**: Kein Board-Format, keine Firmware-Änderung. Im Rahmen von Spec 011 werden zwei Fragen
  beantwortet: (1) Am PC: Der Kandidaten-Kern aus 011 (Arbeitshypothese minGRU, siehe
  `rekurrenter-kern`) mit und ohne N-Gramm/PPM-Vorhersage aus dem Thema-Korpus, gemischt über ein
  winziges Gate aus Zähl-Merkmalen (Ordnung, Häufigkeit, Entropie), bei gleicher RAM-Arena; dazu
  ein reines N-Gramm/PPM als Untergrenze. Gemessen S1 (Themenhälfte), 3 Seeds, gegen die
  Rauschschwelle; zusätzlich mit der Tabellengröße als Variable (z. B. 0,25 / 1 / 2 MB), damit
  man sieht, ob sich das Flash lohnt. (2) Auf dem Board: der ohnehin geplante Mikrobenchmark für
  zufällige 32-B-Lesezugriffe außerhalb des gemappten Megabytes. Ergebnis ist ein Abschnitt im
  Laborbericht mit klarer Empfehlung: Spec 013 bauen oder Schritt 8 streichen.
- **Appetite**: small (wenige Tage innerhalb von 011; die Board-Messung ist schon eingeplant)
- **Trade-offs**: Gewinnt eine belastbare Entscheidung für den teuersten Teil (neues Format, Parität,
  evtl. Amendment) zu geringen Kosten, und zwar am richtigen Kern statt am Q&A-Transformer, der
  ersetzt werden soll. Opfert keinen Produktfortschritt. Risiko: Mit ~1 MB synthetischem Korpus
  fällt der Gewinn klein oder vorlagenhaft aus; das ist aber genau die Information, die fehlt.
- **Rabbit holes**: Ein eigenes Context-Mixing-System à la PAQ nachbauen (viele Modelle, SSE) statt
  eines einzigen N-Gramm/PPM mit kleinem Gate; Korpus-Beschaffung für deutschen Themen-Fließtext
  (Lizenzen) ausufern lassen; Engram-artige *gelernte* Embeddings statt Zähltabellen — das ist
  ein zweiter, eigener Versuch und gehört nur mit festem Zeitdeckel hinein.

### Option B — Spec 013 direkt bauen
- **Sketch**: Gleich ein N-Gramm-Image im freien Flash, Mischer in Firmware und PC-Referenz, Parität,
  Benchmark gegen `chemie-nodemcu`, auf dem heutigen Transformer oder dem 012-Kern.
- **Appetite**: large (Format, C-Kernel, Python-Referenz, Paritätstests, Board-Läufe; evtl.
  Constitution-Amendment zu II)
- **Trade-offs**: Liefert am schnellsten etwas auf dem Board. Baut aber auf einer ungeprüften
  Analogie, misst auf dem heutigen Kern S1-Scheinerfolge (13,3 Bit/Zeichen sind leicht zu schlagen)
  und verbessert keine Faktenkennzahl. Widerspricht Constitution V (Komplexität erst nach Messung).
- **Rabbit holes**: Hash-Kollisionen und Tabellenlayout, bitgenaue Parität eines Mischers ohne FPU,
  Zusammenspiel mit Spec 012, wenn der Kern wechselt.

### Option C — Nicht weiterverfolgen
- **Sketch**: Schritt 8 aus der Roadmap in den Ideenspeicher verschieben, kein Vorversuch.
- **Appetite**: none
- **Trade-offs**: Spart die Tage für den Vorversuch. Lässt die einzige Architekturidee der Recherche,
  die das Flash:RAM-Verhältnis von 100:1 ausnutzt, ungeprüft liegen; die Board-Messung der
  Flash-Zugriffe braucht 011 ohnehin.
- **Rabbit holes**: keine

## Recommendation

**Option A.** Sie beantwortet die Ziele aus `problem.md` (wissen, ob es sich lohnt; an einer
sinnvollen Kennzahl; Tempo-Kosten gemessen) mit kleinstem Einsatz und hängt sich an Arbeit, die die
Roadmap in Schritt 6 schon vorsieht. Sie misst am künftigen Sprachkern statt am Q&A-Transformer und
vermeidet so den S1-Scheinerfolg. Option B ist verfrüht, Option C verschenkt eine billige Klärung.

Gate für Spec 013 (Vorschlag für den Laborbericht): Spec 013 nur, wenn der Kern mit Gedächtnis S1
(Themenhälfte) über der Rauschschwelle senkt, der Gewinn mit der Tabellengröße wächst (sonst lohnt
das Flash nicht) und die gemessenen Flash-Zugriffe unter 5 % der Zeit pro Zeichen bleiben.

## Out of Scope (for the recommended option)

- Board-Format, Firmware-Code und Paritätstests für das Gedächtnis (erst Spec 013)
- Faktenqualität F1–F9; Fragenverstehen und Antwortbau (009/010)
- Auswahl des Kerns (`rekurrenter-kern` / 011), Sub-Bit-Gewichte (`subbit-gewichte`),
  Product-Key-Speicher und kNN-LM (`unbelegte-architekturen`)
- Beschaffung neuer Korpora jenseits dessen, was mit klarer Lizenz schon vorliegt
- Constitution-Amendment zu II (erst wenn 013 kommt)

## Assumptions to Validate

- Spec 011 kommt und hat einen echten Sprachkern, dessen S1 aussagekräftig ist (nicht 13,3 wie der
  Q&A-Transformer).
- Der vorhandene Korpus (synthetische Vorlagen, Kurzerklärungen, ggf. lizenzfreier Fließtext) reicht,
  um einen Effekt zu sehen; sonst ist das selbst ein Ergebnis.
- Freier Text bleibt nach Spec 010 ein Teil des Produkts (Begrüßung, Smalltalk, Abweisung), sodass
  bessere Sprachvorhersage überhaupt Wert hat.
- Zufällige Flash-Lesezugriffe außerhalb des Fensters kosten pro Zeichen deutlich weniger als die
  Rechenzeit des Kerns (Überschlag in research.md, ungemessen).
