# Foundry gates — aud16-release

**Status:** NOT READY — 18 blocker(s), 0 waiver(s)
**Generated:** 2026-12-18T19:56:24.754Z
**Run:** `/home/node/.jaisiu/workspace/jaisiu/runs/aud16-release`

## Gate A — Hierarchy freeze: FAIL

| Check | Status | Detail |
|---|---|---|
| Streamed GDS present | pass | gds/photonip_aud16.gds · 1 cells · photonip_aud16 |
| LEF abstract present | pass | lef/photonip_aud16.lef · photonip_aud16 · 4000 × 2840 µm · 42 pin(s) |
| Abstract size matches the hardened die | fail | LEF 4000 × 2840 µm; GDS 2836.000 × 2836.000 µm — the abstract and the die describe different sizes, so re-floorplan |
| Abstract exposes the block interface | pass | 42 LEF pin(s) |
| Run started from a decidable request | pass | resolved `photonip.aud16.lp` on `ihp-sg13g2`; ceiling `audited` |
| Hardened netlist present | fail | no top_netlist.v or top_detail.v |
| RTL functional simulation | not_run | not run: no rtl-sim-report.json; run `photonip rtl-sim --out <run>` |
| Cocotb block simulation | not_run | no cocotb-report.json; run `photonip rtl-sim --cocotb` |

## Gate B — Density-aware routing and fill: NOT_RUN

| Check | Status | Detail |
|---|---|---|
| Local/global density measured | not_run | no harden/tapeout/density.json |
| Fill-aware precheck clean | not_run | the official precheck has no completion line (still running or aborted); partial empty tables are not a pass |

## Gate C — Antenna and via integrity: NOT_RUN

| Check | Status | Detail |
|---|---|---|
| Antenna/via log present | not_run | no harden/tapeout/antenna-via-log.json entries |

## Gate D — Foundry signoff authority: NOT_RUN

| Check | Status | Detail |
|---|---|---|
| Official DRC deck | not_run | no drc RDB |
| Official antenna deck | not_run | no antenna RDB |
| Official density deck | not_run | no official density RDB |
| Electrical rule checks (well and latch-up tables) | not_run | no well/latch-up table in the DRC deck log; the PDK has no separate ERC deck |
| LVS against schematic netlist | not_run | no lvs run; run photonip signoff decks --run <dir> --decks lvs |
| Post-synthesis gate-level simulation | not_run | not run: no gate-level.json; run `photonip signoff simulations --run <dir> --execute` (required by digital block(s): cpu, npu, sram, rom, pqc, link, interconnect, plic, timer, watchdog, clock, debug, gpio, uart, spi, i2c, i2s, dsp, dac, adc) |
| Post-layout simulation | not_run | not run: no post-layout.json; a routed netlist plus SDF simulation has not been run (required by digital block(s): cpu, npu, sram, rom, pqc, link, interconnect, plic, timer, watchdog, clock, debug, gpio, uart, spi, i2c, i2s, dsp, dac, adc) |
| IR/EM integrity | not_run | not run: no harden/reports/ir-em-evidence.json; run the irem stage (required by digital block(s): cpu, npu, sram, rom, pqc, link, interconnect, plic, timer, watchdog, clock, debug, gpio, uart, spi, i2c, i2s, dsp, dac, adc) |
| Multi-corner timing/power | not_run | not run: no harden/reports directory (required by digital block(s): cpu, npu, sram, rom, pqc, link, interconnect, plic, timer, watchdog, clock, debug, gpio, uart, spi, i2c, i2s, dsp, dac, adc) |
| GDS streams back in clean and on grid | not_run | no harden/tapeout/stream-check.json; run `photonip signoff stream-check --run <dir>` |

## Gate E — Tapeout package closure: FAIL

| Check | Status | Detail |
|---|---|---|
| Tapeout package manifest | fail | no harden/tapeout/package.json |

## Gate F — not applicable

this run declares no board — no board.json at its root, so it owes no board check. That is the absence of an obligation, not a pass.

## Simulations

| Simulation | Status | Report |
|---|---|---|
| behavioral | pass | bench-report.json |

