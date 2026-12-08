# ESP8266 flash/cache memory subsystem as a bottleneck for streaming ~600 KB of int8 weights

Research context: NodeMCU (ESP-12E/F), PlatformIO espressif8266@4.2.1 (Arduino core 3.1.x), CPU 160 MHz, weights at
0x40258000 (flash offset 0x58000, inside the first mapped MB), aligned 32-bit loads, ~600 KB streamed per character,
measured 208 ms/char.

Source-access note: esp8266.com, moddable.com, nerdralph.blogspot.com, mjt.me.uk and docs.espressif.com could not be fetched
from this session (network allowlist). Findings from those sites come from search-engine snippets only and are marked
"(snippet)". GitHub sources (esp8266/Arduino core source, PlatformIO board files, mhightower83 wiki) were read directly.

## 1. How the ESP8266 flash cache works (size, IRAM sharing, line size, miss penalty, streaming, prefetch)

### Takeaway
Memory-mapped flash is a 1 MB virtual window at 0x40200000 backed by an instruction cache made of one or two 16 KB IRAM
blocks (32 KB by default, 16 KB with the MMU options). A miss stalls the CPU while the SPI controller fetches a line of
32 bytes; that size is inferred from oscilloscope timing, not documented. For a 600 KB stream the cache gives no reuse,
so every 32-byte line is one blocking SPI transaction. No source documents any prefetch.

### Cited Findings
- The chip has 64 KB of instruction RAM: one dedicated 32 KB block plus two 16 KB blocks. The two 16 KB blocks serve either as IRAM or as the instruction cache for code run from flash. Flash-resident code can total up to 1 MB. — [esp8266/Arduino doc/mmu.rst](https://github.com/esp8266/Arduino/blob/master/doc/mmu.rst)
- The ROM API is `Cache_Read_Enable(map, p, v)` (ROM address 0x40004678). `map` = 0 selects the even 1 MB flash block and 1 the odd one (flash address bit 20). `p` is probably bit 21. `v` = 0 selects a 16 KB cache and 1 selects 32 KB. NONOS SDK 2.x always sets 32 KB. — [core source cores/esp8266/mmu_iram.cpp](https://github.com/esp8266/Arduino/blob/master/cores/esp8266/mmu_iram.cpp); [mhightower83 wiki: Cache_Read_Enable](https://github.com/mhightower83/Arduino-ESP8266-misc/wiki/Cache_Read_Enable)
- Registers: CACHE_FLASH_CTRL_REG 0x3FF0000C (bit 0 flush start, bit 1 empty flag, bit 8 read enable). DPORT 0x3FF00024 is ORed with 0x8 to enable one 16 KB IRAM block as cache, or 0x18 for 32 KB. SPI0 control bit 17 `SPI_ENABLE_AHB` enables the flash caching path. The replacement policy and associativity are unknown. — [mhightower83 wiki: Cache_Read_Enable](https://github.com/mhightower83/Arduino-ESP8266-misc/wiki/Cache_Read_Enable)
- The core enables the cache with `Cache_Read_Enable(0, 0, size)`, so the first MB of flash maps to 0x40200000. Our weights at offset 0x58000 plus about 0x92000 end below 0x100000 and are reachable. — [mmu_iram.cpp](https://github.com/esp8266/Arduino/blob/master/cores/esp8266/mmu_iram.cpp)
- IRAM and ICACHE (memory-mapped flash) require aligned 32-bit access. Only DRAM (about 98 KB) allows 8- and 16-bit access. — [doc/mmu.rst](https://github.com/esp8266/Arduino/blob/master/doc/mmu.rst)
- "On a cache miss, a delay occurs as the instructions are read from flash via the SPI bus." The docs give no cycle count. — [doc/mmu.rst](https://github.com/esp8266/Arduino/blob/master/doc/mmu.rst)
- The Sming docs say flash access is "approximately 12x slower" than RAM, but only on cache misses. A cache hit runs at full RAM speed. — [Sming memory docs](https://sming.readthedocs.io/en/latest/information/memory.html) (claimed, no method given)
- Logic-analyzer measurement (2015): with a 40 MHz SPI clock, a cache-fill burst lasted "a little over 2 µs", about 85–90 clock pulses, in quad mode. The author concludes that "the burst corresponds to reading 32 bytes ... therefore the cache line size is likely 32 bytes." — [Nerd Ralph: ESP8266 SPI flash performance](http://nerdralph.blogspot.com/2015/03/esp8266-spi-flash-performance.html) (snippet; measured but inferred line size)
- Espressif states "32 bytes is read per command" on a cache refill for ESP chips. Flash read commands are sent only on a cache miss, and a Dual SPI refill is roughly half as fast as Quad SPI. — [esptool docs: SPI Flash Modes (ESP8266 page)](https://docs.espressif.com/projects/esptool/en/latest/esp8266/advanced-topics/spi-flash-modes.html) (snippet; claimed)

### Inferences
- With 32-byte lines, streaming 600 KB means about 19,200 line fills per character (600 × 1024 / 32). The cache can hold at most 32 KB, so it helps only the code and activations, never the weights.
- Each fill blocks the CPU. Approximate SPI bus time per 32-byte line (command + address + mode/dummy + 256 data bits; my calculation):
  - QIO (0xEB): about 8 + 6 + 6 + 64 ≈ 84–90 clocks, which matches Nerd Ralph's 85–90 pulses.
  - DIO (0xBB): about 8 + 12 + 4 + 128 ≈ 152 clocks.
  - DOUT/QOUT: the address goes out on one line, so about 8 + 24 + 8 + 128 (DOUT) or + 64 (QOUT).

  Per character, from bus time alone:

  | Mode | SPI clock | Per line | Per character (19,200 lines) |
  |---|---|---|---|
  | DIO | 40 MHz | ≈ 3.8 µs | ≈ 73 ms |
  | QIO | 40 MHz | ≈ 2.2 µs | ≈ 42 ms |
  | DIO | 80 MHz | ≈ 1.9 µs | ≈ 37 ms |
  | QIO | 80 MHz | ≈ 1.1 µs | ≈ 21 ms |

  These figures exclude miss-handling overhead in the cache controller, so the real stall is somewhat higher.
- The PlatformIO `nodemcuv2` default is DIO at 40 MHz (see section 3). Under that default, roughly 35% or more of the measured 208 ms (≥ 73 ms) is probably pure flash stall. Switching to QIO at 80 MHz could save roughly 50 ms per character, about 25%, which would give about 6.3 chars/s instead of 4.8. This is an estimate to verify on the board.
- At 160 MHz, one QIO 40 MHz line fill (≈ 2.2 µs) costs about 350 CPU cycles. The int8 MAC work on 32 bytes takes on the order of 32–64 cycles. The loop is therefore strongly memory-bound unless the compute per byte grows.

### Gaps
- No official cache line size, associativity, replacement policy or miss penalty in CPU cycles for the ESP8266. The Technical Reference Manual does not document the cache.
- No source confirms or rules out hardware prefetch or a line-fill buffer. The Nerd Ralph capture showed isolated bursts, which suggests no sequential prefetch (inference only).
- Whether the cache issues continuous-read/"XIP mode bits" to skip the command byte on consecutive misses is unknown.

## 2. Measured throughput of memory-mapped reads vs spi_flash_read / ESP.flashRead, per flash mode and clock

### Takeaway
Hardly any absolute ESP8266 MB/s numbers are published. The relative numbers agree: QIO is about 2× DIO, and 80 MHz is about
2× 40 MHz, so up to about 4× from DIO 40 to QIO 80 on raw reads. Our own run already moves about 2.9 MB/s including compute,
which shows that the slower forum figures were not pure streaming tests.

### Cited Findings
- Forum timing test, reading 160 KB from flash: about 100 ms with DIO at 40 MHz SPI and an 80 MHz CPU, and about 46 ms with QIO at 80 MHz SPI and a 160 MHz CPU. QIO was faster in every pairing tested. — [esp8266.com thread p=49088](https://esp8266.com/viewtopic.php?p=49088) (snippet; measured, read method unknown)
- The same forum results are cited elsewhere as only about a 14% reduction in read time when going from dual to quad, which conflicts with the 2× claims below. — (snippet via search, secondary blog citing esp8266.com; [esp8266.com thread p=49088](https://esp8266.com/viewtopic.php?p=49088))
- Moddable: going from 2 to 4 data pins doubles SPI flash read speed, and going from 40 to 80 MHz doubles it again (4× combined). On their display workload the real-world gain was about 50%, because "making flash read access four times faster does not make everything run four times faster". — [Moddable blog: Faster Flash](https://moddable.com/blog/faster-flash/) (snippet; partly measured)
- Espressif esptool table: QOUT is about 15% slower than QIO. DIO is about 45% slower than QIO; another version of the page says DOUT is about 50% slower than QIO. DIO is about 5% faster than DOUT. — [esptool SPI flash modes](https://docs.espressif.com/projects/esptool/en/latest/esp8266/advanced-topics/spi-flash-modes.html) (snippet; claimed, partly ESP32-generic text)
- QIO cache fill: about 2 µs per 32 bytes at 40 MHz, which is about 16 bytes/µs during the burst, or roughly 60 µs/KB. — [Nerd Ralph](http://nerdralph.blogspot.com/2015/03/esp8266-spi-flash-performance.html) (snippet; measured burst, not sustained throughput)
- `ESP.flashRead()` simply calls the SDK `spi_flash_read(address, (uint32_t*)data, size)`. — [core source Esp.cpp](https://github.com/esp8266/Arduino/blob/master/cores/esp8266/Esp.cpp)
- The SPI0 hardware data buffer is SPI0W0..W15. Core code limits single SPI0 commands to 64 bytes (`mosi_bits > 64*8` / `miso_bits > 64*8`). — [core source core_esp8266_spi_utils.cpp](https://github.com/esp8266/Arduino/blob/master/cores/esp8266/core_esp8266_spi_utils.cpp)

### Inferences
- Our measurement: 600 KB in 208 ms, including all compute, is at least 2.9 MB/s effective. The forum's 1.6 MB/s (160 KB in 100 ms at DIO 40) cannot be a pure 32-bit streaming figure for the same setup. It probably included byte-wise or library overhead.
- `spi_flash_read` moves at most 64 bytes per SPI command through the W0–W15 FIFO, with the CPU polling and then copying from the FIFO registers. That halves the command overhead per byte compared with 32-byte cache lines. It also adds the SDK cache disable/enable per call, a register-to-RAM copy, and the RAM re-read during compute. The net gain over memory-mapped streaming is expected to be small, roughly ±20% (inference, unmeasured).
- A useful microbenchmark on our board: time 600 KB of aligned `uint32_t` loads from 0x40258000 (XOR-accumulate) against `spi_flash_read` into a 4 KB DRAM buffer in a loop. Run each at DIO/QIO × 40/80 MHz. The difference from 208 ms is the compute share.

### Gaps
- No published ESP8266 benchmark gives sustained MB/s for memory-mapped 32-bit sequential reads, or for `spi_flash_read`, per mode and clock. The forum tables could not be fetched in full.
- No data on QOUT or DOUT specifically on the ESP8266.

## 3. Setting flash mode/frequency in PlatformIO; what NodeMCU modules and flash chips support; risks

### Takeaway
The PlatformIO `nodemcuv2` board defaults to `flash_mode: dio` and `f_flash: 40000000L`. QIO and 80 MHz are opt-in through
`board_build.flash_mode = qio` and `board_build.f_flash = 80000000L`. They are written into the image header by elf2bin.
QIO works only if the flash chip has its QE bit handled and the module wires IO2/IO3 (GPIO9/10), and many ESP-12E NodeMCUs
boot only in DIO.

### Cited Findings
- PlatformIO `boards/nodemcuv2.json`: `"f_cpu": "80000000L", "f_flash": "40000000L", "flash_mode": "dio"`, ldscript `eagle.flash.4m1m.ld`. — [platform-espressif8266 nodemcuv2.json](https://github.com/platformio/platform-espressif8266/blob/develop/boards/nodemcuv2.json)
- The core's PlatformIO build script defines `FLASHMODE_${BOARD_FLASH_MODE.upper()}` and passes `--flash_mode $BOARD_FLASH_MODE --flash_freq <MHz>` to elf2bin, which writes them into the image header. The PlatformIO options `board_build.flash_mode` and `board_build.f_flash` override these board values. — [esp8266/Arduino tools/platformio-build.py](https://github.com/esp8266/Arduino/blob/master/tools/platformio-build.py), [platform-espressif8266 builder/main.py](https://github.com/platformio/platform-espressif8266/blob/develop/builder/main.py)
- The core reads the frequency from header byte 3 low nibble: 0x0 = 40 MHz, 0x1 = 26 MHz, 0x2 = 20 MHz, 0xF = 80 MHz. — [core_esp8266_flash_quirks.cpp](https://github.com/esp8266/Arduino/blob/master/cores/esp8266/core_esp8266_flash_quirks.cpp)
- Arduino docs: DOUT is the most compatible and slowest mode, and QIO the fastest. Depending on the flash chip and wiring, the fastest mode may not work. ESP8285 requires DOUT. — [doc/ideoptions.rst](https://github.com/esp8266/Arduino/blob/master/doc/ideoptions.rst)
- Espressif: QIO uses two extra GPIOs (9/10) for flash. Some ESP-12E modules on some (not all) NodeMCU boards are dual-I/O only and boot only with `--flash-mode dio`. 80 MHz can cause crashes if the flash or board cannot sustain it. — [esptool Flash Modes (ESP8266)](https://docs.espressif.com/projects/esptool/en/latest/esp8266/esptool/flash-modes.html) (snippet)
- The Arduino core stubs out the SDK's `user_spi_flash_dio_to_qio_pre_init()` as an empty function, so the SDK's vendor-specific QE-bit enabling is not used. The SDK hook (NONOS ≥ 2.1.0) handled ISSI (0x9D) and MXIC (0xC2), which have QE at SR1 bit 6, and GigaDevice GD25Q16C/GD25Q32C (0x1640C8/0x1840C8), which have QE at SR2 bit 1. Other chips are assumed to have QE at S9 with a 16-bit WRSR. The wiki author found that "many flash chips only work in DOUT mode" in a limited sample, and that some modules labelled DIO only worked in DIO although the chip seemed QIO-capable. — [core_esp8266_phy.cpp](https://github.com/esp8266/Arduino/blob/master/cores/esp8266/core_esp8266_phy.cpp); [mhightower83 wiki: Flash DIO to QIO Mode](https://github.com/mhightower83/Arduino-ESP8266-misc/wiki/Flash-DIO-to-QIO-Mode)
- A GD25Q32 user (ID 0xC8 4016) got checksum errors without a mode flag and needed to force DIO, although the chip datasheet supports QIO. — [esp8266.com p=65970](https://esp8266.com/viewtopic.php?p=65970) (snippet)
- XMC flash: when the header frequency is above 26 MHz, the core sets the XM25QH32B output drive strength to 100% (SR3, volatile write) at boot. The comment notes that the XM25QH32C's encoding differs, so the "100%" setting means 25% on the C part. This is a known reliability quirk for XMC at 40/80 MHz. — [core_esp8266_flash_quirks.cpp](https://github.com/esp8266/Arduino/blob/master/cores/esp8266/core_esp8266_flash_quirks.cpp)

### Inferences
- Safe experiment ladder: DIO/40 (current) → DIO/80 → QIO/80. Only `board_build.*` changes are needed. Read the chip ID with `ESP.getFlashChipId()` first; a vendor byte of 0xEF means Winbond, 0xC8 GigaDevice, 0x20 XMC, 0x68 Boya. On a Winbond W25Q32 the QE bit is S9, so the generic path fits. GigaDevice GD25Q32C needs its QE bit in SR2, which the Arduino core does not set itself. A QIO header with QE unset will fail to boot or read garbage.
- If QIO fails on the module, DIO at 80 MHz still roughly halves the bus time, which makes it the lower-risk first step.
- On most ESP-12E/F modules GPIO9/10 are routed to flash /HOLD and /WP, but NodeMCU boards expose them as SD2/SD3. Anything connected there breaks QIO. With QIO those pins must stay unused.
- Changing flash mode or frequency changes the binary header but not the UTNY/UTKI format. Per CLAUDE.md, however, a change to the PC/board parity or a budget is feature-level, and only the timing budget changes here.

### Gaps
- No source states which flash chips are on current NodeMCU v2/v3 clones in practice (W25Q32, GD25Q32, XMC XM25QH32, BoyaMicro BY25Q32). The board must be inspected.
- No ESP8266-specific source on BoyaMicro QE-bit layout or 80 MHz stability.

## 4. MMU / cache-size options in Arduino core 3.x and their effect on flash-heavy code

### Takeaway
Cache size is selectable at build time: 32 KB (default, "balanced") or 16 KB, which trades 16 KB of cache for IRAM. For a
600 KB weight stream the cache size barely matters for the weights, but it matters for the inner-loop code. A larger cache
cannot be configured. The best lever is putting the hot kernels in IRAM (`IRAM_ATTR`) so that only weights miss.

### Cited Findings
- Menu options and defines: Balanced 32 KB cache + 32 KB IRAM (`MMU_ICACHE_SIZE 0x8000`, `MMU_IRAM_SIZE 0x8000`); 16 KB cache + 48 KB IRAM; 16 KB cache + 48 KB IRAM with a shared second heap (`MMU_IRAM_HEAP`, needs the non-32-bit access exception handler); 16 KB cache + 32 KB IRAM + 16 KB unshared second heap at 0x40108000. "With just 16KB cache, execution of code out of flash may be slowed by more cache misses"; the docs give no numbers. — [doc/mmu.rst](https://github.com/esp8266/Arduino/blob/master/doc/mmu.rst)
- PlatformIO flags: `PIO_FRAMEWORK_ARDUINO_MMU_CACHE32_IRAM32` (default), `..._MMU_CACHE16_IRAM48`, `..._MMU_CACHE16_IRAM48_SECHEAP_SHARED`, `..._MMU_CACHE16_IRAM32_SECHEAP_NOTSHARED`. `..._MMU_EXTERNAL_128K` and `..._MMU_EXTERNAL_1024K` set `MMU_EXTERNAL_HEAP` for an external SPI SRAM chip and keep the 32 KB cache. `..._MMU_CUSTOM` is also available. — [tools/platformio-build.py](https://github.com/esp8266/Arduino/blob/master/tools/platformio-build.py)
- In PR #7060, a reviewer wrote: "I heard the impact to performance was minimal in your tests." No benchmark numbers were published. — [esp8266/Arduino PR #7060](https://github.com/esp8266/Arduino/pull/7060)
- Non-32-bit access to IRAM goes through an exception handler that saves and restores 16+ registers ("very slow") and uses at least 256 bytes of stack. — [doc/mmu.rst](https://github.com/esp8266/Arduino/blob/master/doc/mmu.rst)

### Inferences
- With 32 KB of cache and a streaming working set of 600 KB, every weight line evicts something. Weights may evict the hot matvec code if that code runs from flash, causing extra code misses per row. Marking the matvec/attention kernels `IRAM_ATTR` (32 KB IRAM default; the 48 KB IRAM option gives room) eliminates this. Under 16 KB cache + 48 KB IRAM, the kernels plus small read-only tables could live in IRAM, and the smaller cache costs little because the weights miss anyway.
- `MMU_EXTERNAL_HEAP` (external 23LC1024-type SPI SRAM) is not a speed path. It is serial SPI too.
- A second IRAM heap could hold about 16 KB of hot weights (e.g. embeddings or a small layer), but only for 32-bit access. That is under 3% of 600 KB, so the gain is marginal.

### Gaps
- No published measurement of 16 KB vs 32 KB cache on a data-streaming workload.

## 5. CPU stall per miss; bulk copy via spi_flash_read vs computing from mapped flash; double buffering; interrupts

### Takeaway
Every cache miss stalls the CPU synchronously. `spi_flash_read` also occupies the CPU: SPI0 has a 64-byte register FIFO,
and no source shows a DMA path for flash reads. True overlap (double buffering with compute running during the transfer)
is therefore not possible on the ESP8266's flash bus. Bulk copy only helps by cutting the command overhead per byte (64-byte
vs 32-byte transactions) and is unlikely to beat memory-mapped streaming by much.

### Cited Findings
- On a miss, "execution stops while an I/O operation loads the missing code". — [mhightower83 wiki: Cache_Read_Enable](https://github.com/mhightower83/Arduino-ESP8266-misc/wiki/Cache_Read_Enable)
- Sming: on a miss, "an interrupt (exception) is generated internally" to perform the flash read. — [Sming memory docs](https://sming.readthedocs.io/en/latest/information/memory.html) (claimed; mechanism not verified)
- `Cache_Read_Disable` suspends the cache for direct flash access. Code that brackets direct flash access must live in IRAM. — [mhightower83 wiki: Cache_Read_Enable](https://github.com/mhightower83/Arduino-ESP8266-misc/wiki/Cache_Read_Enable)
- ISRs must not touch PROGMEM or flash code and must be `IRAM_ATTR`. — [Sming memory docs](https://sming.readthedocs.io/en/latest/information/memory.html)
- The SPI0 command path is limited to 64 bytes per transaction (W0–W15). — [core_esp8266_spi_utils.cpp](https://github.com/esp8266/Arduino/blob/master/cores/esp8266/core_esp8266_spi_utils.cpp)

### Inferences
- Bulk-copy cost per 64 bytes: one command (QIO: about 20 overhead clocks + 128 data clocks) plus copying 16 words from the FIFO to DRAM, plus an SDK call with cache off/on. It then needs DRAM reloads during compute. Net effect: possibly about 10–20% less bus time than 32-byte line fills, offset by the extra copy. It is worth one measurement, not a redesign.
- A copy also hurts in another way. While `spi_flash_read` runs, the cache is disabled, so any interrupt whose handler is in flash crashes the system. WiFi is not used here, but timers and serial ISRs must be in IRAM.
- A real lever is to reduce bytes streamed per character, since the stall is proportional to bytes. Options include 4-bit weights (halves fill count), reusing each weight line for several outputs or tokens, or keeping the hottest matrices in DRAM. About 40–50 KB of free DRAM could hold roughly 8% of the weights.
- Overlap of compute with fetch exists only inside the hardware itself (if any), and no source documents it.

### Gaps
- No measurement found comparing `spi_flash_read`-into-DRAM vs memory-mapped streaming on the ESP8266.
- Not verified whether the ESP8266's HSPI/SPI DMA (I2S/SLC DMA) can be pointed at the flash bus. All sources describe SPI0 flash reads as CPU-polled.

## 6. 160 MHz CPU with 80 MHz flash stability; does CPU clock affect flash throughput?

### Takeaway
160 MHz CPU with 80 MHz flash is a common combination. The forum's fastest configuration used exactly that. Stability depends
on the flash chip and module (XMC gets a drive-strength fix in the core). No source cleanly separates the effect of CPU clock
from SPI clock on flash throughput.

### Cited Findings
- The forum test's fastest pairing was QIO at 80 MHz SPI with a 160 MHz CPU (160 KB in about 46 ms), compared with about 100 ms for DIO at 40 MHz with an 80 MHz CPU. CPU and SPI clocks changed together, so their effects cannot be separated. — [esp8266.com p=49088](https://esp8266.com/viewtopic.php?p=49088) (snippet)
- 80 MHz flash "can cause crashes" if the flash or board cannot sustain it. — [esptool Flash Modes (ESP8266)](https://docs.espressif.com/projects/esptool/en/latest/esp8266/esptool/flash-modes.html) (snippet)
- The core boosts XMC output drive above 26 MHz flash clock for reliability. — [core_esp8266_flash_quirks.cpp](https://github.com/esp8266/Arduino/blob/master/cores/esp8266/core_esp8266_flash_quirks.cpp)
- CPU loops scale about linearly with CPU clock (float loop 431 → 216 ms, int loop 56 → 28 ms, 80 → 160 MHz). — [Arduino forum benchmark](https://forum.arduino.cc/t/benchmark-esp32-esp8266-arduino-due-teensy3-6/325526) (measured)

### Inferences
- The SPI flash clock is set by the header (40 or 80 MHz) and is independent of the CPU clock, so raw line-fill time in µs should not change with CPU frequency. At 160 MHz each miss costs twice as many CPU cycles, which is why a memory-bound kernel gains less than 2× from 80 → 160 MHz.
- If the share of 208 ms that does not scale with CPU clock is large, that confirms memory stalls. A cheap A/B test: measure ms/char at CPU 80 and 160 MHz with the same flash settings. If the time is T80 = C·2 + M and T160 = C + M, then M = 2·T160 − T80.

### Gaps
- No ESP8266 source documents the internal clock tree for the SPI0 flash clock (e.g. derived from the 80 MHz APB vs the CPU PLL).
- No stability statistics (failure rates) for 80 MHz flash on NodeMCU clones.
