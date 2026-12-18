# Programming manual — PRIZM AUD16

How to bring the AUD16 up, load a program into it and read the results back.

> **Scope.** The boot path, the memory map and the register access rules are
> **measured** — they come from `spec/device.json`, `rtl/photonip_aud16_pkg.sv`
> and the constants header. The **bench** described in §6 is a functional
> instruction-set model, **not** an RTL simulation of the silicon. There is no
> gate-level model and no silicon behaviour in this document.

---

## 1 · The boot sequence

1. **Reset.** `rst_n` is asserted low at power-on. It is asynchronous; the
   design's own logic synchronises its deassertion internally.
2. **Clock.** `sys_clk` runs at 100 MHz (10.000 ns). `rtc_clk` runs at
   32.768 kHz (30 517.578 ns). Both are declared in
   `constraints/photonip_aud16.sdc`.
3. **Fetch.** The core begins at the reset address in the boot ROM
   (`rom.mmio`, 32 KiB declared; 1 KiB of boot code per
   `flow/hardening-plan.json` → `memory.bootRomBytes`).
4. **Program.** The boot code loads the application into the system SRAM
   (`sram.mmio`, 64 KiB) and jumps to it.
5. **Interrupts.** The PLIC (`plic.mmio`, 64 sources) routes the peripheral
   interrupts to the core's machine-mode interrupt input.

**The exact boot code is not in this repository.** What is here is the
*program* the bench runs — `tb/program.asm` and `tb/program.hex` — which is
a benchmark program, not the ROM image.

## 2 · The memory map

The authoritative map is `spec/device.json` → `memoryMap` — **18 regions**.
The constants the RTL uses are in `rtl/photonip_aud16_pkg.sv` and
`rtl/photonip_aud16_constants.svh`.

| Region | Size (B) | What lives there |
|---|---|---|
| `rom.mmio` | 32 768 | the boot ROM |
| `sram.mmio` | 65 536 | system SRAM — port A is AXI4-Lite, port B is the NPU tile port |
| `npu.mmio` | 65 536 | the NPU's register window |
| `pqc.mmio` | 16 384 | the peripheral quality controller |
| `link.mmio` | 16 384 | the high-speed link |
| `timer.mmio` | 4 096 | the timer |
| `watchdog.mmio` | 4 096 | the watchdog |
| `plic.mmio` | 4 096 | the interrupt controller, 64 sources |
| `clock.mmio` | 4 096 | the clock and reset generator |
| `debug.mmio` | 4 096 | the debug block |
| `gpio.mmio` | 4 096 | the 8 general-purpose I/O |
| `uart.mmio` | 4 096 | the UART |
| `spi.mmio` | 4 096 | the SPI master |
| `i2c.mmio` | 4 096 | the I2C master |
| `i2s.mmio` | 4 096 | the I2S digital audio interface |
| `dsp.mmio` | 4 096 | the biquad filter bank and mixer |
| `dac.mmio` | 4 096 | the stereo sigma-delta DAC |
| `adc.mmio` | 4 096 | the stereo sigma-delta ADC |

**There is no NPU SRAM in this configuration.** The plan declares
`npuSramKiB: 0` and `npuBanks: 0`, so no NPU SRAM macro is instantiated. The
`npu.mmio` window is a register window, not a memory.

## 3 · Access rules

- **One outstanding transaction.** Every AXI4-Lite slave in this design is
  single-outstanding, and the crossbar arbitrates one shared DMA channel
  between the CPU and the NPU. A driver that issues a second request before
  the first completes will stall.
- **The SRAM's second port belongs to the NPU.** Port B is the NPU tile
  port; the CPU reaches the array through the NPU's registers, not directly.
- **The NPU is programmed through registers, not memory.** The `npu.mmio`
  window carries the matrix base addresses, the dimensions and the control
  registers; the vectors themselves are loaded through the SRAM's native
  port.
- **The DSP is 16-bit.** The filter bank and the mixer work in 16-bit
  fixed-point arithmetic. A 32-bit value carrying 16-bit samples is not the
  same thing, and the RTL distinguishes them.

## 4 · Interrupts

The PLIC has **64 sources** (`rtl/harden/photonip_aud16_flat.sv` instantiates
`photonip_plic` with `.N_SOURCES(64)`). The core takes a machine-mode
interrupt through PicoRV32's `irq` input, which the flat top drives from
`cpu_irq`.

The `irq` line, the PLIC source mapping and the priority scheme are
**specified** in the RTL and the spec. **No interrupt behaviour has been
simulated at RTL level** — `L-RTL-SIM` is INCONCLUSIVE.

## 5 · The NPU

The array is **4 × 4 INT8 MACs** — 16 384 MACs, 16 per cycle
(`reports/simulation.json` → `npu`). The flat port module is
`rtl/harden/photonip_aud16_npu_flat.sv`; the AXI4-Lite wrapper is
`rtl/photonip_aud16_npu.sv`.

| Figure | Value | Tier |
|---|---|---|
| MACs | 16 384 | modelled |
| MACs per cycle | 16 | modelled |
| Peak GOPS | 3.2 | modelled |
| Achieved GOPS | 0.548 | measured (functional ISS) |
| Utilisation | 96.97 % | measured (functional ISS) |
| Compute cycles per inference | 1 024 | measured (functional ISS) |

**Achieved GOPS is far below peak** because it includes the control and
polling overhead over four inferences, not just the array's dense peak.
`reports/simulation.json` → `notes` says so.

## 6 · The bench

The deterministic vectors are in `tb/vectors.json` and `tb/vectors.svh`. The
testbench is `tb/tb_photonip_aud16.sv` — a self-checking NPU testbench that
drives the AXI4-Lite register window, uses the native SRAM port to load
vectors, and compares against the golden values.

**The reference bench is the functional ISS**, not RTL:
`reports/bench-report.json` → `notes[0]` says *"Functional RV32I + NPU model,
not an RTL or gate-level simulation."* The result was:

| | |
|---|---|
| Workload | 16 × 16 × 16 matrix multiplication with ReLU activation, four seeds |
| Vectors | 4 / 4 pass, `maxAbsError: 0` on every vector |
| Instructions / cycles | 2 016 / 2 989 |
| IPC | 0.674 |
| Bus transactions / wait cycles | 2 524 / 2 524 |

To run the RTL version of the NPU testbench:

```bash
make bench
```

which is:

```bash
iverilog -g2012 -o tb.vvp \
  rtl/photonip_aud16_axi_if.sv \
  rtl/photonip_aud16_axi_memory.sv \
  rtl/photonip_aud16_npu_flat.sv \
  rtl/photonip_aud16_npu.sv \
  tb/tb_photonip_aud16.sv
vvp tb.vvp
```

**Note that this needs Icarus Verilog, which this repository does not
redistribute.** The `make bench` target says so and exits non-zero with the
reason if it is not installed.

## 7 · The core-vs-model comparison

`tb/tb_rv32imc_core.sv` runs a core-only program on PicoRV32 and prints the
values left in the result window, so the RTL's answer can be compared with
the interpreter's.

```bash
make rtl-sim
```

which is:

```bash
iverilog -g2012 -o sim.vvp rtl/picorv32.v tb/tb_rv32imc_core.sv && vvp sim.vvp
```

**This comparison has not been run on the machine that produced this
repository** — `L-RTL-SIM` is INCONCLUSIVE and
`reports/rtl-sim-report.json` is absent. The command is published; its
result is not claimed.

## 8 · The debug interface

The device declares a **RISC-V Debug 0.13 abstract-command subset**
(`spec/device.json` → `compatibility.debug`) and carries five JTAG pins:
`jtag_tck`, `jtag_tdi`, `jtag_tdo`, `jtag_tms`, `jtag_trst_n`. The debug
block is `photonip_debug`.

**The debug interface has not been exercised.** There is no debug-session
log in `reports/`.

## 9 · What this manual does not tell you

- **How the device behaves at 100 MHz.** No netlist was synthesised, so no
  timing exists.
- **What the converters sound like.** No analogue model, no THD+N, no SNR.
- **Whether the debug port works.** It has not been exercised.
- **What happens on a real die.** There is no silicon, and the routed die in
  `gds/` is a different design (see `gds/README.md`).

See `docs/WHAT-THIS-IS-NOT.md`.
