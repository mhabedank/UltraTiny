# UltraTiny convenience targets. NodeMCU (ESP8266, current target): specs/005-nodemcu-port/quickstart.md.
# Legacy ESP32 targets (flash-model, monitor, qemu): specs/001-esp32-tiny-lm/quickstart.md.
PORT        ?= /dev/ttyUSB0
MODEL       ?= models/starter.utny
BUILD_DIR   ?= build
MODEL_MAX   := 2097152

# NodeMCU (contracts/flash-layout.md); keep in sync with firmware-nodemcu/include/layout.h
NODEMCU_MODEL      ?= models/nodemcu.utny
NODEMCU_MODEL_ADDR := 0x58000
NODEMCU_MODEL_MAX  := 688128
# Knowledge image of hybrid models (specs/008-wissens-compiler/contracts/image-format.md)
FACTS              ?= models/chemie.utki
NODEMCU_FACTS_ADDR := 0x100000
NODEMCU_FACTS_MAX  := 58982
NODEMCU_QC_ADDR    := 0x110000
NODEMCU_QC_MAX     := 58982
ESPTOOL            ?= esptool.py
PIO_BUILD          := firmware-nodemcu/.pio/build/nodemcuv2
BOARD              ?= nodemcu

.PHONY: test test-python test-runtime flash-model monitor budget starter nodemcu qemu observe \
	observe-host nodemcu-build nodemcu-flash nodemcu-flash-model nodemcu-flash-facts nodemcu-monitor \
	spark-loss hybrid-smoke knowledge questions lab-smoke lab-host nodemcu-lab-build nodemcu-lab-flash \
	nodemcu-lab-flash-image nodemcu-restore

test: test-python test-runtime

test-python:
	cd training && uv run ruff check . && uv run pytest -q

test-runtime:
	cmake -S runtime -B $(BUILD_DIR) && cmake --build $(BUILD_DIR) -j && ctest --test-dir $(BUILD_DIR) --output-on-failure

# Train the starter model end to end (Foundational, T035).
starter:
	cd training && uv run ut pipeline --config configs/starter.toml --out runs/starter

# Knowledge images of every topic under topics/ (specs/008-wissens-compiler).
knowledge:
	cd training && for t in ../topics/*/; do \
		id=$$(basename $$t); \
		uv run ut knowledge build --topic $$t --out ../models/$$id.utki && \
		uv run ut knowledge cases --image ../models/$$id.utki --out ../models/$${id}_cases.tsv || exit 1; \
	done

# Question side (specs/009-fragen-verstehen): images, lexicon cases of every topic with a
# questions.toml (forms + the suite's robust/reverse/unseen sets; chemistry also the short test),
# and question cases of every committed model models/<topic>-<run>.utny that has a cases file
# (all sets of bench/suites/<topic>; design B as <run>_bqcases.tsv with <run>.utqc).
questions: knowledge
	cd training && for t in ../topics/*/; do \
		id=$$(basename $$t); \
		[ -f $$t/questions.toml ] || continue; \
		sets=""; for s in robust reverse unseen; do \
			f=../bench/suites/$$id/sets/$$s.tsv; [ -f $$f ] && sets="$$sets --set $$f"; \
		done; \
		[ $$id = chemie ] && sets="$$sets --set data/eval/kurzarbeit.tsv"; \
		uv run ut questions lexcases --topic $$t --image ../models/$$id.utki $$sets \
			--out ../models/$${id}_lexcases.tsv || exit 1; \
	done; \
	for m in ../models/*-*.utny; do \
		n=$$(basename $$m .utny); topic=$${n%%-*}; \
		[ -f ../models/$$topic.utki ] && [ -f ../models/$${n}_qcases.tsv ] || continue; \
		sets=""; for f in ../bench/suites/$$topic/sets/*.tsv; do sets="$$sets --set $$f"; done; \
		uv run ut questions cases --model $$m --image ../models/$$topic.utki $$sets \
			--out ../models/$${n}_qcases.tsv || exit 1; \
		[ -f ../models/$$n.utqc ] || continue; \
		uv run ut questions cases --model $$m --image ../models/$$topic.utki $$sets \
			--qc ../models/$$n.utqc --out ../models/$${n}_bqcases.tsv || exit 1; \
	done

# Hybrid pipeline smoke run on CPU (specs/006-hybrid-chemielehrer quickstart §4).
hybrid-smoke:
	cd training && uv run ut pipeline --config configs/hybrid-smoke.toml --out runs/hybrid-smoke --device cpu

# Train the NodeMCU PoC model (specs/005-nodemcu-port): starter architecture, context 104.
nodemcu:
	cd training && uv run ut pipeline --config configs/nodemcu.toml --out runs/nodemcu --device cpu

# Live loss chart of training runs on the Spark (tools/loss_viewer.py, opens the browser).
SPARK         ?= dienstollama@cst-ai-02
SPARK_PATTERN ?= *-s*.log
spark-loss:
	python3 tools/loss_viewer.py --ssh $(SPARK) --pattern '$(SPARK_PATTERN)'

# --- NodeMCU (ESP8266) firmware, specs/005-nodemcu-port/contracts/flash-layout.md ---
nodemcu-build:
	cd firmware-nodemcu && pio run

nodemcu-flash:
	cd firmware-nodemcu && pio run -t upload --upload-port $(PORT)

# Flash only the model area (0x58000); firmware stays untouched. NODEMCU_MODEL=... picks the file.
nodemcu-flash-model:
	@test -f "$(NODEMCU_MODEL)" || { echo "Model file not found: $(NODEMCU_MODEL)"; exit 1; }
	@size=$$(wc -c < "$(NODEMCU_MODEL)"); if [ $$size -gt $(NODEMCU_MODEL_MAX) ]; then \
		echo "Model too large for the NodeMCU model area: $$size > $(NODEMCU_MODEL_MAX) bytes"; exit 1; fi
	@magic=$$(head -c 4 "$(NODEMCU_MODEL)"); if [ "$$magic" != "UTNY" ]; then \
		echo "Not a UTNY model file (magic '$$magic')"; exit 1; fi
	$(ESPTOOL) --port $(PORT) write_flash $(NODEMCU_MODEL_ADDR) "$(NODEMCU_MODEL)"

# Flash only the knowledge image (0x100000, outside the mapped megabyte), specs/008.
# FACTS=... picks the file; 90 % of the 64 KB area at most (constitution I headroom).
nodemcu-flash-facts:
	@test -f "$(FACTS)" || { echo "Knowledge image not found: $(FACTS)"; exit 1; }
	@size=$$(wc -c < "$(FACTS)"); if [ $$size -gt $(NODEMCU_FACTS_MAX) ]; then \
		echo "Knowledge image too large: $$size > $(NODEMCU_FACTS_MAX) bytes"; exit 1; fi
	@magic=$$(head -c 4 "$(FACTS)"); if [ "$$magic" != "UTKI" ]; then \
		echo "Not a UTKI knowledge image: $(FACTS)"; exit 1; fi
	$(ESPTOOL) --port $(PORT) write_flash $(NODEMCU_FACTS_ADDR) "$(FACTS)"

# Flash only the question classifier (design B, specs/009) to 0x110000. QC=... picks the file.
nodemcu-flash-qc:
	@test -f "$(QC)" || { echo "Classifier not found: $(QC)"; exit 1; }
	@size=$$(wc -c < "$(QC)"); if [ $$size -gt $(NODEMCU_QC_MAX) ]; then \
		echo "Classifier too large: $$size > $(NODEMCU_QC_MAX) bytes"; exit 1; fi
	@magic=$$(head -c 4 "$(QC)"); if [ "$$magic" != "UTQC" ]; then \
		echo "Not a UTQC classifier: $(QC)"; exit 1; fi
	$(ESPTOOL) --port $(PORT) write_flash $(NODEMCU_QC_ADDR) "$(QC)"

# Clear the classifier area: the board answers with design A again.
nodemcu-erase-qc:
	$(ESPTOOL) --port $(PORT) erase_region $(NODEMCU_QC_ADDR) 0x10000

nodemcu-monitor:
	cd firmware-nodemcu && pio device monitor -p $(PORT) -b 115200

# --- Legacy ESP32 (specs/001-esp32-tiny-lm) ---
# Flash only the model partition; firmware stays untouched (User Story 3).
flash-model:
	@test -f "$(MODEL)" || { echo "Model file not found: $(MODEL)"; exit 1; }
	@size=$$(wc -c < "$(MODEL)"); if [ $$size -gt $(MODEL_MAX) ]; then \
		echo "Model too large: $$size bytes > $(MODEL_MAX)"; exit 1; fi
	@magic=$$(head -c 4 "$(MODEL)"); if [ "$$magic" != "UTNY" ]; then \
		echo "Not a UTNY model file (magic '$$magic')"; exit 1; fi
	parttool.py --port $(PORT) --partition-table-file firmware/partitions.csv \
		write_partition --partition-name model --input "$(MODEL)"

monitor:
	cd firmware && idf.py -p $(PORT) monitor

# Constitution I budget gate, default board nodemcu (model: NODEMCU_MODEL, firmware sizes when
# built). Legacy: make budget BOARD=esp32 (model: MODEL, firmware sizes from firmware/build).
ifeq ($(BOARD),esp32)
BUDGET_ARGS = --board esp32 --model ../$(MODEL) $(if $(wildcard firmware/build),--idf-build ../firmware/build)
else
BUDGET_ARGS = --board nodemcu --model ../$(NODEMCU_MODEL) $(if $(wildcard $(PIO_BUILD)/firmware.bin),--pio-build ../$(PIO_BUILD)) $(if $(wildcard $(FACTS)),--facts ../$(FACTS))
endif
budget:
	cd training && uv run python ../tools/budget_report.py $(BUDGET_ARGS)

# Run firmware + model in QEMU (emulated ESP32, interactive). Quit: Ctrl-A, then X.
qemu:
	tools/qemu_run.sh $(abspath $(MODEL))

# Observability viewer (specs/002-observability): starts QEMU with the console on TCP, sends the
# demo prompts with /trace json, shows probabilities, timings, profile and /stats; stops QEMU.
# Real board: make observe OBSERVE_SRC="--port /dev/ttyUSB0"
# Every run writes a JSONL log to logs/ (OBSERVE_LOG= disables it).
OBSERVE_SRC  ?= --qemu
OBSERVE_ARGS ?= --demo 5
OBSERVE_LOG  ?= logs/observe-$(shell date +%Y%m%d-%H%M%S).jsonl
OBSERVE_LOGARG = $(if $(OBSERVE_LOG),--log $(abspath $(OBSERVE_LOG)))
observe:
	cd training && uv run python ../tools/observe.py $(OBSERVE_SRC) --model $(abspath $(MODEL)) $(OBSERVE_LOGARG) $(OBSERVE_ARGS)

# Same viewer against the PC runtime (build/utiny-host --console), no emulator needed.
observe-host: test-runtime
	cd training && uv run python ../tools/observe.py --host --model $(abspath $(MODEL)) $(OBSERVE_LOGARG) $(OBSERVE_ARGS)

# --- Core lab (specs/011-kern-labor/contracts/lab-cli.md) ---
LAB_SMOKE ?= $(abspath $(BUILD_DIR))/lab-smoke

# One tiny run per core on chess (CI); results go to LAB_SMOKE, not into bench/results/lab.
lab-smoke:
	cd training && for c in T0 T1 G S R; do uv run ut lab run --config configs/lab/smoke.toml \
		--core $$c --size tiny --seed 1 --device cpu --eval-limit 8 \
		--out $(LAB_SMOKE)/runs --results $(LAB_SMOKE)/results || exit 1; done

# Lab C library on the host: utlab-host and CTest lab_* (bit-exact steps, kernel checksums).
lab-host:
	cmake -S runtime -B $(BUILD_DIR) && cmake --build $(BUILD_DIR) -j && ctest --test-dir $(BUILD_DIR) -R lab_ --output-on-failure

nodemcu-lab-build:
	cd firmware-nodemcu && pio run -e nodemcu-lab

nodemcu-lab-flash:
	cd firmware-nodemcu && pio run -e nodemcu-lab -t upload --upload-port $(PORT)

# Lab weight image (UTLB) into the model area; `make nodemcu-restore` puts the product back.
nodemcu-lab-flash-image:
	@test -f "$(IMAGE)" || { echo "Lab image not found: IMAGE=$(IMAGE)"; exit 1; }
	@size=$$(wc -c < "$(IMAGE)"); if [ $$size -gt $(NODEMCU_MODEL_MAX) ]; then \
		echo "Lab image too large for the model area: $$size > $(NODEMCU_MODEL_MAX) bytes"; exit 1; fi
	@magic=$$(head -c 4 "$(IMAGE)"); if [ "$$magic" != "UTLB" ]; then \
		echo "Not a UTLB lab image: $(IMAGE)"; exit 1; fi
	$(ESPTOOL) --port $(PORT) write_flash $(NODEMCU_MODEL_ADDR) "$(IMAGE)"

# Product firmware and model back after a lab session (FR-002); knowledge image untouched.
nodemcu-restore: nodemcu-flash nodemcu-flash-model
