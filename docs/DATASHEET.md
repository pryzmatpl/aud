# Datasheet — PRIZM AUD16

**PRIZM AUD16** · device id `photonip.aud16` · profile `photonip.aud16.lp`

> **This is not a vendor datasheet.** Every number below is either a
> **measurement** of an artefact in this repository or an explicitly
> labelled **model**. There is no silicon-proven number anywhere in this
> document, because there is no silicon. The tier column tells you which is
> which, and `make verify` re-derives every row.

---

## 1 · Overview

| Parameter | Value | Tier | Source |
|---|---|---|---|
| Description | PRIZM AUD16 — 16-bit audio SoC with a native fixed-point DSP path | — | `spec/device.json` → `title` |
| Family / variant | AUD16 / A16 | measured | `spec/device.json` → `profile` |
| ISA / ABI | RV32IMC / ilp32 | measured | `spec/device.json` → `compatibility` |
| Bus | AXI4-Lite, 32-bit data | measured | `spec/device.json` → `compatibility` |
| Address width | 32 bit | measured | `spec/device.json` → `compatibility` |
| Debug | RISC-V Debug 0.13 abstract-command subset | measured | `spec/device.json` → `compatibility` |
| Process / PDK | 130 nm · `ihp-sg13g2` | measured | `flow/hardening-plan.json` → `pdk` |
| Blocks | 20 | measured | `spec/device.json` → `blocks` |
| Wires / pads | 75 / 42 | measured | `spec/device.json` |
| Clock | 100 MHz | measured | `constraints/photonip_aud16.sdc` |
| NPU | 4 × 4 INT8 MACs (16 384 MACs, 16/cycle) | **modelled** | `reports/simulation.json` |
| Die (floorplan) | 2.840 × 2.840 mm | modelled | `spec/floorplan.json` |
| Utilisation | 35.6 % | modelled | `spec/floorplan.json` |
| Power | 110.0 mW total (107.0 mW dynamic, 3.04 mW leakage) | **modelled** | `reports/simulation.json` |
| Release gates closed | **0 of 10** | measured | `reports/tapeout-readiness.json` |

## 2 · Compatibility boundary

**Read this before relying on any number above.**

This design is **not silicon**. The statements below are reproduced from
`spec/device.json` → `compatibility` and are the boundary of what may be
claimed.

### Claimed

- ISA-level interoperability with RV32IMC + Zicsr machine-mode software
- AXI4-Lite master/slave integration at 32-bit data width
- A 16-bit signed sample path end to end: I2S interface, sigma-delta
  converters and the DSP engine all carry 16-bit samples
- A native 16-bit fixed-point DSP datapath: biquad filtering and mixing in
  16-bit arithmetic, not 32-bit arithmetic carrying 16-bit samples

### Not claimed

- Silicon-proven timing, power or yield
- A foundry DRC/LVS signoff
- Any vendor, product or mask compatibility
- A THD+N, SNR or dynamic-range figure: no converter has been simulated
  against an analogue model, so the audio performance of the signal chain is
  not characterised
- The analogue behaviour of the sigma-delta loop: the decimation filter and
  the analog output stage are specified, not verified
- A 16-bit processor: the control core is a 32-bit RV32IMC machine, and the
  16-bit width is a property of the audio sample path
- USB Audio Class compliance: the USB interface is not part of this device

### Notes

- This is an interoperable reference device, not a product replica.
- The CPU is a wrapper around a core-agnostic RV32IMC AXI4-Lite master; the
  core itself is an external IP choice — here, **PicoRV32** (ISC), vendored
  at `rtl/picorv32.v`.
- The GDS is a floorplan with block footprints, pads, power grid and bus
  spines. **It is not placed-and-routed.**
- Block areas and powers are architectural estimates; see
  `spec/device.json` → `estimates.basis`.

## 3 · Design envelope

| Parameter | Value | Tier |
|---|---|---|
| Peak GOPS | 3.2 | **modelled** |
| GOPS per W | 29.09 | **modelled** |
| Energy per MAC | 68.75 pJ | **modelled** |
| Core utilisation | 35.6 % | **modelled** |
| Block area | 1.518 mm² | **modelled** |
| Die area | 8.066 mm² | **modelled** |
| Dynamic power | 106.96 mW | **modelled** |
| Leakage power | 3.04 mW | **modelled** |
| Total power | 110.00 mW | **modelled** |

**Every one of these is modelled**, and `spec/device.json` →
`estimates.basis` says exactly how:

> *"Architectural estimate: block areas from the declared macro/IP
> assumptions, dynamic power from activity-scaled block budgets, leakage at
> 2 mW/mm² (1.2 V, 25 °C, 130 nm). Not characterised, not extracted, not
> signoff."*

**No electrical characteristic in this table is measured.** There is no
extracted power, no IR-drop number, no EM number, no characterised cell
library in a signoff state.

### Thermal

**Not applicable.** The device declares no thermal envelope, so the ledger
records `L-ENVELOPE` as NOT_APPLICABLE — the absence of an obligation, not a
pass.

## 4 · Pins

**42 pins.** The authoritative list is `reports/interface-freeze.json` →
`blocks[0].pins`; the abstract is `gds/photonip_aud16.lef`.

| Group | Pins |
|---|---|
| Power | `vdd_core`, `vdd_io`, `vdd_aon`, `vss_core`, `vss_io`, `vss_aon` |
| Clocks / reset | `clk`, `rtc_clk`, `rst_n` |
| Debug | `jtag_tck`, `jtag_tdi`, `jtag_tdo`, `jtag_tms`, `jtag_trst_n` |
| I2S | `i2s_bclk`, `i2s_lrck`, `i2s_din`, `i2s_dout` |
| Audio analogue | `dac_out_p`, `dac_out_n`, `adc_in_p`, `adc_in_n` |
| Link | `link_tx_p`, `link_tx_n`, `link_rx_p`, `link_rx_n` |
| SPI | `spi_sck`, `spi_cs_n`, `spi_mosi`, `spi_miso` |
| I2C | `i2c_scl`, `i2c_sda` |
| UART | `uart_tx`, `uart_rx` |
| GPIO | `gpio_0` … `gpio_7` |

## 5 · Clocks and resets

| Clock | Period | Frequency | Source |
|---|---|---|---|
| `sys_clk` | 10.000 ns | 100 MHz | `constraints/photonip_aud16.sdc` |
| `rtc_clk` | 30 517.578 ns | 32.768 kHz | `constraints/photonip_aud16.sdc` |

`rst_n` is asynchronous, with zero input delay in the SDC — the constraint
does not invent a setup requirement the design does not have.

## 6 · AC timing

**There is no AC timing data for this design.**

No netlist was synthesised, so no static timing analysis exists.
`reports/re-measure.json` records `sta.typ`, `sta.slow` and `sta.fast` as
`not_run`, with the reason *"no routed die"*. There is therefore **no WNS, no
TNS, no setup slack and no hold slack** to quote.

> A design note in this project's history quotes a slow-corner WNS of
> **−7.2264 ns**. **That number is not in this release.** It was measured
> against a netlist this design does not describe, and quoting it here would
> be a false claim about the current state.

## 7 · Simulation

| Evidence | Result | Tier |
|---|---|---|
| Functional bench | **PASS**, 4 vectors, 2 989 cycles, IPC 0.674, 0.55 achieved GOPS, 97.0 % NPU utilisation | measured (**functional ISS**) |
| NPU utilisation | 1056 busy cycles of 1056 | measured (**functional ISS**) |
| RTL simulation | **not run** — `L-RTL-SIM` is INCONCLUSIVE | — |
| Gate-level simulation | **not run** — Gate D | — |
| Post-layout simulation | **not run** — Gate D | — |

`reports/bench-report.json` → `notes[0]` says it plainly: *"Functional RV32I
+ NPU model, not an RTL or gate-level simulation."*

## 8 · Verification

| Check | Result |
|---|---|
| Functional NPU vectors | 4 / 4 pass, `maxAbsError: 0` on every vector |
| Local DRC subset | passes — 4 rule families, 0 violations (`reports/drc-report.json`) |
| SG13G2 DRC deck, over the **floorplan** | ran, 0 violations, `signoff: false` |
| SG13G2 antenna deck, over the **floorplan** | ran, 0 violations, `signoff: false` |
| SG13G2 density deck, over the **floorplan** | ran, **277 violations**, `signoff: false` |
| SG13G2 LVS deck | **not run** — no netlist to compare against |
| Manufacturing test plan | **none** — `G-R1-FUNCTEST` is INCONCLUSIVE |
| Coverage report | **none** |

**The local DRC subset is not a foundry DRC signoff.** Its own
`coverage.note` says so, and it lists the five rule families it does **not**
cover: device rules, well and implant rules, antenna rules, 45-degree and
notch-specific corner rules, and latch-up, ESD and seal-ring rules.

## 9 · Next steps to tape-out

In order, with the owner of each:

1. **Execute the hardening flow** on this design — synthesis, partition
   place-and-route, the stitch. Today `harden/pnr`, `harden/netlist`,
   `harden/reports` and `harden/gds` do not exist. *Owner: the flow.*
2. **Re-run the SG13G2 decks against the routed die** — DRC, antenna,
   density, LVS. The decks over the floorplan are not a die's verdict.
   *Owner: the flow.*
3. **Run multi-corner STA** — `sta.typ`, `sta.slow`, `sta.fast`.
   *Owner: the flow.*
4. **Resolve the die-size disagreement** — the LEF says 4000 × 2840 µm, the
   rendering says 2836 × 2836 µm, the plan says 4000 × 2840 µm and the
   legacy routed die says 4000 × 4190 µm. Four numbers, one design.
   *Owner: the designer.*
5. **Close the density finding** — 277 violations on the floorplan; the
   routed die's fill status is unknown. *Owner: the designer.*
6. **Name an accountable human owner and sign.** `G-R1-SIGNOFF` is a FAIL and
   only a human can close it. *Owner: a person.*

**Until all six are done, this device is not tape-out ready**, and the
ledger will keep saying so.

## 10 · Sign-off status

**0 of 10 release gates closed.** 28 gates: 9 pass, 1 fail, 16 inconclusive,
2 not applicable. `G-R1-SIGNOFF` is the FAIL.

See `docs/SIGNOFF-STATUS.md` for every gate, and
`docs/WHAT-THIS-IS-NOT.md` for the full list of things this datasheet does
not claim.
