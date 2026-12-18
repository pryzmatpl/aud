# Architecture — PRIZM AUD16

The AUD16 is a 16-bit audio SoC on one AXI4-Lite fabric. This document names
the blocks, the fabric they share, the memory map they address, and where
each fact comes from.

**Every path in this document is inside this repository**, and every number is
re-derived by `make verify`.

## 1 · The shape of the thing

```
                         ┌──────────────────────────────────┐
                         │            cpu                   │
                         │  PicoRV32 (RV32IMC), AXI4-Lite  │
                         └───────────────┬──────────────────┘
                                         │  master
   ┌─────────────────────────────────────┴──────────────────────────────────┐
   │                     interconnect — AXI4-Lite crossbar                 │
   └──┬──────────┬──────────┬──────────┬──────────┬──────────┬──────────┘
      │          │          │          │          │          │
   ┌──▼──┐   ┌───▼───┐  ┌───▼───┐  ┌──▼───┐  ┌──▼───┐  ┌──▼───┐
   │ sram│   │  rom  │  │  npu  │  │  dsp │  │i2s   │  │ dsp  │
   │64KiB│   │ 32KiB │  │4×4INT8│  │biquad│  │      │  │ dac  │
   └──┬──┘   └───────┘  └───┬───┘  └──────┘  └──┬───┘  └──┬───┘
      │                    │                     │        │
      │              ┌─────▼─────┐          ┌────▼────┐ ┌─▼─────┐
      │              │    pqc    │          │   adc   │ │  ...  │
      │              └───────────┘          └─────────┘ └───────┘
      │
   ┌──▼──────────┬──────────┬─────────┬──────────┬──────────┬──────────┐
   │    plic     │ watchdog │  timer  │   uart   │   spi    │   i2c   │
   └─────────────┴──────────┴─────────┴──────────┴──────────┴──────────┘
                                   ▲
        ┌──────────────────────────┴───────────┐
        │  clock · debug · gpio · link        │
        └──────────────────────────────────────┘
```

The ASCII diagram is a reading aid. The authoritative statement of the
topology is `rtl/harden/photonip_aud16_flat.sv` — the synthesisable flat
top — and the authoritative statement of the block set is
`spec/device.json` → `blocks`.

## 2 · The twenty blocks

Every row names the block id (from `spec/device.json` → `blocks`) and the
module the flat top actually instantiates for it (from
`rtl/harden/photonip_aud16_flat.sv`). The two agree, and `make verify`
checks that the flat top instantiates 20 distinct modules with 0
register-file stubs.

| Block | Module | Role |
|---|---|---|
| `cpu` | `picorv32_axi` | the RV32IMC control core |
| `interconnect` | `photonip_axi_crossbar_flat` | the AXI4-Lite crossbar: 2 masters, 1 outstanding transaction each |
| `sram` | `photonip_axi_sram_64k` | 64 KiB system SRAM, dual-port (AXI4-Lite + native NPU port) |
| `rom` | `photonip_boot_rom_1k` | the boot ROM |
| `npu` | `photonip_aud16_npu_flat` | the 4 × 4 INT8 MAC array, flat ports for synthesis/P&R |
| `pqc` | `photonip_pqc` | the peripheral quality controller |
| `link` | `photonip_link` | the high-speed link block |
| `timer` | `photonip_timer` | the timer |
| `watchdog` | `photonip_watchdog` | the watchdog |
| `plic` | `photonip_plic` | the platform-level interrupt controller, 64 sources |
| `clock` | `photonip_clk_rst` | the clock and reset generator |
| `debug` | `photonip_debug` | the debug block (RISC-V Debug 0.13 abstract-command subset) |
| `gpio` | `photonip_gpio` | the general-purpose I/O |
| `uart` | `photonip_uart` | the UART |
| `spi` | `photonip_spi` | the SPI master |
| `i2c` | `photonip_i2c` | the I2C master |
| `i2s` | `photonip_aud16_i2s` | the I2S digital audio interface |
| `dsp` | `photonip_aud16_aud_dsp` | the native 16-bit fixed-point DSP: biquad filter bank and mixer |
| `dac` | `photonip_aud16_sd_dac` | the stereo 16-bit sigma-delta DAC |
| `adc` | `photonip_aud16_sd_adc` | the stereo 16-bit sigma-delta ADC |

The **wiring** — which port connects to which, and the clock and reset
domains — is `spec/wiring.json`. The **pin names** are
`reports/interface-freeze.json` → `blocks[0].pins`: 42 pins.

## 3 · The fabric

One AXI4-Lite, 32-bit data, 32-bit address.

- **Two masters**: the CPU (`picorv32_axi`) and the NPU's native port.
- **One outstanding transaction per master.** The crossbar arbitrates a
  shared DMA channel between them; the arbitration is in the flat top, not
  in a separate block.
- **Every peripheral is a single-outstanding AXI4-Lite slave.**

The interface definition is `rtl/photonip_aud16_axi_if.sv`; the crossbar is
`rtl/photonip_aud16_crossbar.sv` in the reference tree and
`rtl/harden/photonip_axi_crossbar_flat.sv` in the synthesisable bundle.

## 4 · The memory map

The authoritative map is `spec/device.json` → `memoryMap` — **18 regions**.
The register constants the RTL uses are in `rtl/photonip_aud16_pkg.sv` and
`rtl/photonip_aud16_constants.svh`.

| Region | Size | Notes |
|---|---|---|
| `rom.mmio` | 32 768 B | the reset vector lives here |
| `sram.mmio` | 65 536 B | port A is AXI4-Lite, port B is the NPU tile port |
| `npu.mmio` | 65 536 B | the NPU's register window |
| `pqc.mmio` | 16 384 B | |
| `link.mmio` | 16 384 B | |
| `timer.mmio`, `watchdog.mmio`, `plic.mmio`, `clock.mmio`, `debug.mmio`, `gpio.mmio`, `uart.mmio`, `spi.mmio`, `i2c.mmio`, `i2s.mmio`, `dsp.mmio`, `dac.mmio`, `adc.mmio` | 4 096 B each | the peripheral register windows |

The memory configuration the flow will build is in
`flow/hardening-plan.json` → `memory`:

```json
{ "systemSramKiB": 64, "systemSramBuiltKiB": 64, "npuSramKiB": 0,
  "npuSramBuiltKiB": 0, "romKiB": 32, "systemBanks": 2, "npuBanks": 0,
  "bootRomBytes": 1024 }
```

**There is no NPU SRAM in this configuration.** The map reserves a 64 KiB
`npu.mmio` window for the NPU's registers, but the plan declares
`npuSramKiB: 0` and `npuBanks: 0`, so no NPU SRAM macro is instantiated. A
reader who assumed a tiled SRAM would be wrong about the die, and the
register window is not a memory.

The register constants the RTL uses are in `rtl/photonip_aud16_pkg.sv` and
`rtl/photonip_aud16_constants.svh`.

## 5 · The clocks

| Clock | Period | Source |
|---|---|---|
| `sys_clk` | 10.000 ns (**100 MHz**) | `constraints/photonip_aud16.sdc` → `create_clock` |
| `rtc_clk` | 30 517.578 ns (32.768 kHz) | `constraints/photonip_aud16.sdc` → `create_clock` |

The reset is asynchronous: `rst_n`, with zero input delay, because the
constraint must not invent a setup requirement the design does not have. The
SDC also sets a 0.15 ns clock uncertainty, a 0.10 ns transition and a
`set_max_fanout 16`.

**No timing result exists.** There is no synthesised netlist, so no STA has
run and no WNS exists to quote — `reports/re-measure.json` says so on the
`sta.typ`, `sta.slow` and `sta.fast` rows.

## 6 · The audio path

```
adc_in_p/n ──▶ sd_adc ──▶ dsp (biquad bank + mixer, 16-bit) ──▶ i2s ──▶ dac_out_p/n
                    ▲                                                    │
                    └──────────────── 16-bit samples ────────────────────┘
```

The path is **16-bit signed end to end**: the I2S interface, the converters
and the DSP engine all carry 16-bit samples. That is a claim in
`spec/device.json` → `compatibility.claimed`, and it is a claim about the
**architecture**.

**It is not a claim about the converters' analogue behaviour.** THD+N, SNR and
dynamic range are specified, not measured — `spec/device.json` →
`compatibility.notClaimed` says so, and this repository repeats it in
`docs/WHAT-THIS-IS-NOT.md`.

## 7 · The memory and the die

| | |
|---|---|
| System SRAM | 64 KiB, 2 banks |
| NPU SRAM | 0 KiB, 0 banks |
| Boot ROM | 32 KiB (1 KiB of boot code) |
| Floorplan die | 2.840 × 2.840 mm (`spec/floorplan.json`) |
| Rendered floorplan GDS | 2836.000 × 2836.000 µm (`gds/photonip_aud16_floorplan.gds.gz`) |
| Hardening plan die | 4.000 × 2.840 mm (`flow/hardening-plan.json`) |

**The three die figures do not agree**, and the disagreement is a finding, not
a rounding artefact. `reports/gates.md` Gate A records it as a FAIL. See
`gds/README.md` §2.

## 8 · The two RTL trees, and why there are two

| Tree | What it is | Where |
|---|---|---|
| the **reference** SoC | readable, with interfaces and modports; the tree a person learns the design from | `rtl/*.sv` |
| the **flat** bundle | synthesisable: no interfaces, flat ports, one module per block | `rtl/harden/*.sv` |

The flat top `rtl/harden/photonip_aud16_flat.sv` is the synthesis entry
point, and the hardening flow synthesises **it**, not the reference tree. The
reference tree's `photonip_aud16_rv32imc_wrapper.sv` and `rv32imc_core.sv`
are the *core socket*; the flat bundle instantiates `picorv32_axi` directly,
because PicoRV32 already speaks AXI4-Lite.

## 9 · What this architecture does NOT establish

- **No timing.** No netlist, no STA, no WNS. (`reports/re-measure.json`.)
- **No die.** The hardening flow has not been executed on this design, so
  there is no placed-and-routed layout. (`reports/gates.md` Gate E.)
- **No power.** The power figures are architectural estimates —
  `spec/device.json` → `estimates.basis`.
- **No silicon.** Nothing here was measured on a fabricated part.
- **No approval.** `G-R1-SIGNOFF` is a FAIL.

See `docs/SIGNOFF-STATUS.md` for every gate, and
`docs/WHAT-THIS-IS-NOT.md` for the full boundary.
