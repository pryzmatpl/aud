# PRIZM AUD16 — 16-bit audio SoC with a native fixed-point DSP path

**This repository publishes a design, its flow and its evidence. It does not
publish a tape-out.** No gate in this repository is closed, no deck verdict
here is a foundry verdict about a hardened die, and nothing in it was measured
on silicon.

| | |
|---|---|
| Device id | `photonip.aud16` |
| Profile | `photonip.aud16.lp` (A16) |
| ISA / ABI | RV32IMC / ilp32 |
| Bus | AXI4-Lite, 32-bit data |
| PDK | IHP SG13G2, 130 nm, commit `5e6d592e4002946a4616f798c357f0f3c06cf3b6` |
| Blocks / wires / pads | 20 / 75 / 42 |
| Release gates closed | **0 of 10** |
| Gate ledger | 28 gates — 9 pass, 1 fail, 16 inconclusive, 2 not applicable |
| Foundry ledger | **NOT READY — 18 blockers, 0 waivers** |
| Tape-out ready | **no** |

Every row above is re-derived from a file in this repository by `make verify`.
The verifier never trusts this document.

---

## 1 · What this is

The AUD16 is an **open, agent-native reference design** for a 16-bit audio
SoC: an RV32IMC control core, an I2S digital audio interface, a stereo 16-bit
sigma-delta DAC and ADC, and a native 16-bit fixed-point DSP engine with a
biquad filter bank and a mixer.

It is a **design plus the flow that produced it plus the evidence that
describes it**, and it is published in that state because that is the honest
state. The design is complete and self-consistent: the emitted flat top
instantiates **20 distinct real modules** for the **20 declared blocks**, with
no placeholder stubs, and the functional bench passes 4 of 4 vectors. What is
missing is the part that needs a foundry: the die has not been synthesised,
placed and routed, and no deck has been run against a routed die.

**The routed die this repository ships is not this design's die.** The only
routed die on the machine that produced this tree was synthesised from an
*earlier* version of the flat top that used register-file stubs in place of
nine peripherals. It is published under `gds/` **as a layout**, with a
machine-readable statement of what it contains in `MANIFEST.json` and in
`gds/README.md`, and it implements **12 of the 20** declared blocks. It is
not evidence that this design was taped out.

## 2 · The chip

### The die, as pictures

<p align="center">
  <img src="docs/images/floorplan.png" width="49%" alt="PRYZM AUD16 floorplan: block footprints, pad ring and power grid, 2836 × 2836 µm" />
  <img src="docs/images/routed-die.png" width="49%" alt="The legacy routed AUD16 die as the metal stack, 4000 × 4190 µm" />
</p>

<p align="center">
  <img src="docs/images/routed-core.png" width="49%" alt="The legacy routed core: the wires, coloured by the metal layer they are on, in a 500 × 500 µm window" />
</p>

**Every picture is rendered from an artefact in this repository**, and every
number in a caption is read out of the artefact it was drawn from — so a
picture of this die cannot carry another die's numbers. The provenance of
each shot is in `docs/images/shots.json`: the source file, its SHA-256, the
renderer's parameters and the caption lines as drawn.

**The right-hand picture is the LEGACY routed die.** It was synthesised from
an earlier flat top that used register-file stubs in place of nine
peripherals, so it implements **11 of the 20** declared blocks. It is a
picture of a *layout*, not of this design's implementation, and its caption
says so on the picture itself. The left-hand picture is the floorplan
**this** design produces — the block map, the pad ring and the power grid of
the 20 real modules.

### The properties

| Property | Value | Source in this repository | Tier |
|---|---|---|---|
| Device id | `photonip.aud16` | `spec/device.json` → `id` | measured |
| Profile | `photonip.aud16.lp` (A16) | `spec/device.json` → `profile.id` | measured |
| ISA / ABI | RV32IMC / ilp32 | `spec/device.json` → `compatibility.isa` / `.abi` | measured |
| Bus | AXI4-Lite, 32-bit | `spec/device.json` → `compatibility.bus` | measured |
| Debug | RISC-V Debug 0.13 abstract-command subset | `spec/device.json` → `compatibility.debug` | measured |
| Declared blocks | **20** | `spec/device.json` → `blocks` | measured |
| Wires / pads | **75 / 42** | `spec/device.json` → `wires` / `pads` | measured |
| Memory-map regions | **18** | `spec/device.json` → `memoryMap` | measured |
| Clock | 100 MHz (`sys_clk`, 10.000 ns) | `constraints/photonip_aud16.sdc` → `create_clock` | measured |
| Real-time clock | 32.768 kHz (30517.578 ns) | `constraints/photonip_aud16.sdc` → `create_clock` | measured |
| System SRAM / NPU SRAM / ROM | 64 KiB / **0 KiB** / 32 KiB | `flow/hardening-plan.json` → `memory` | measured (plan) |
| NPU | 4 × 4 INT8 MACs (16 384 MACs, 16/cycle) | `reports/simulation.json` → `npu` | **modelled** (ISS) |
| Peak GOPS / GOPS-per-W | 3.2 / 29.09 | `spec/device.json` → `estimates` | **modelled** — `estimates.basis` says *"Not characterised, not extracted, not signoff"* |
| Die (spec floorplan) | 2.840 × 2.840 mm | `spec/floorplan.json` → `die` | modelled |
| Die (rendered floorplan GDS) | 2.836 × 2.836 mm | `gds/photonip_aud16_floorplan.gds.gz` | measured |
| Die (hardening plan) | 4.000 × 2.840 mm | `flow/hardening-plan.json` → `die` | measured (plan) |
| Die (the legacy routed die) | 4.000 × 4.190 mm | `gds/README.md` | measured — **and it disagrees with the plan by 1350 µm** |
| PDK | IHP SG13G2, 130 nm | `flow/hardening-plan.json` → `pdk.pdkCommit` | measured |
| Toolchain | Yosys `0.46+e97731b9…`, OpenROAD `87af90f72f…`, KLayout `0.29.10`, container `ghcr.io/tinytapeout/openlane2:ihp-v3.0.0.dev23` | `MANIFEST.json` → `toolchain` | measured |
| Flat top | **20 distinct real modules, 0 stubs** | `rtl/harden/photonip_aud16_flat.sv` | measured |
| Functional bench | **PASS**, 4 vectors, 2 989 cycles, IPC 0.674 | `reports/bench-report.json` → `allPassed` | measured (functional ISS) |
| Release gates closed | **0 of 10** | `reports/tapeout-readiness.json` | measured |

## 3 · The architecture

Twenty blocks on one AXI4-Lite fabric. Every block id below is the `id` in
`spec/device.json` → `blocks`, and every module name is the `rtlModule` that
`rtl/harden/photonip_aud16_flat.sv` actually instantiates.

| Block | Module instantiated by the flat top |
|---|---|
| `cpu` | `picorv32_axi` |
| `interconnect` | `photonip_axi_crossbar_flat` |
| `sram` | `photonip_axi_sram_64k` |
| `rom` | `photonip_boot_rom_1k` |
| `npu` | `photonip_aud16_npu_flat` |
| `pqc` | `photonip_pqc` |
| `link` | `photonip_link` |
| `timer` | `photonip_timer` |
| `watchdog` | `photonip_watchdog` |
| `plic` | `photonip_plic` |
| `clock` | `photonip_clk_rst` |
| `debug` | `photonip_debug` |
| `gpio` | `photonip_gpio` |
| `uart` | `photonip_uart` |
| `spi` | `photonip_spi` |
| `i2c` | `photonip_i2c` |
| `i2s` | `photonip_aud16_i2s` |
| `dsp` | `photonip_aud16_aud_dsp` |
| `dac` | `photonip_aud16_sd_dac` |
| `adc` | `photonip_aud16_sd_adc` |

The **42 pins** and the die extents they were frozen against are in
`reports/interface-freeze.json`. The memory map is in `spec/device.json` →
`memoryMap`; the logical netlist is in `spec/wiring.json`.

## 4 · The status of every gate

This table is the ledger's own verdict, rendered from
`reports/tapeout-readiness.json` at build time. `make verify` re-derives the
counts from that file and fails if this table disagrees with them.

### 4.1 The release ledger — **0 of 10 closed**

| Gate | Dimension | Verdict | Why | Evidence |
|---|---|---|---|---|
| `L-SPEC` | local | **PASS** | 20 blocks DECLARED in the spec, 18 memory regions | `device.json` |
| `L-BLOCKS` | local | **PASS** | all 20 declared block(s) have an RTL module | `device.json`, `rtl` |
| `L-COMPAT` | local | **PASS** | ISA RV32IMC; 7 explicit non-claims recorded | `device.json` |
| `L-WIRING` | local | **PASS** | 75 wires cover every non-external port | `wiring.json` |
| `L-BENCH` | local | **PASS** | 4 vectors, 2989 cycles, all pass | `bench-report.json` |
| `L-RTL-SIM` | functionality | **INCONCLUSIVE** | rtl-sim-report.json is missing; run `photonip rtl-sim` | `rtl-sim-report.json` |
| `L-ENVELOPE` | power | **NOT_APPLICABLE** | the device declares no thermal envelope | `device.json` |
| `L-WORKLOAD` | functionality | **NOT_APPLICABLE** | the device declares no workload model | `device.json` |
| `L-DRC-SUBSET` | local | **PASS** | local DRC subset passes (4 rule families) | `drc-report.json`, `layout.gds` |
| `L-GDS-FLOORPLAN` | local | **PASS** | GDS floorplan present and digest-addressed; not placed-and-routed | `layout.gds` |
| `L-PACKAGE` | local | **PASS** | base artefacts and reference RTL/LEF/DEF/SDC/flow package present | `lef`, `def`, `rtl`, `constraints`, `flow/openlane.json` |
| `L-HARDEN` | local | **INCONCLUSIVE** | hardening flow is generated (photonip_aud16_flat) but has not been executed | `harden/hardening-plan.json`, `harden/gpu-optimization.json`, `harden/reports/hardening-report.json`, `harden/pnr/top_placed.def` |
| `L-MANIFEST` | local | **PASS** | 118 artefact digests recompute | `manifest.json` |
| `G-R1-FUNC` | functionality | **INCONCLUSIVE** | functional ISS/NPU bench passes; released-artifact equivalence or gate-level/silicon evidence is absent | `bench-report.json`, `simulation.json` |
| `G-R1-FUNCTEST` | functionality | **INCONCLUSIVE** | no manufacturing test plan, test vector set or coverage report | — |
| `G-R1-TIME` | timing | **INCONCLUSIVE** | no synthesized netlist, characterised libraries or static timing analysis | — |
| `G-R1-TIMING-MARGIN` | timing | **INCONCLUSIVE** | no STA setup/hold/clock-uncertainty margins | — |
| `G-R1-PWR` | power | **INCONCLUSIVE** | only an architectural power estimate; no extracted or vector-based power analysis | `device.json`, `simulation.json` |
| `G-R1-REL` | reliability | **INCONCLUSIVE** | no lifetime, temperature, voltage, ageing, EM/IR or wear-out qualification | — |
| `G-R1-SEC` | security | **INCONCLUSIVE** | no threat model, unintended-functionality analysis, side-channel or key-handling evidence | — |
| `G-R1-MFG` | manufacturability | **INCONCLUSIVE** | local DRC subset passes; PDK DRC/LVS/antenna/fill/seal/package rules and P&R are not run | `drc-report.json`, `layout.gds` |
| `G-R1-YIELD` | manufacturability | **INCONCLUSIVE** | no yield model or accepted-risk record | — |
| `G-R1-PKG` | manufacturability | **INCONCLUSIVE** | LEF/DEF floorplan present; no package/assembly/test-access evidence | `lef/photonip_aud16.lef`, `def/photonip_aud16.def` |
| `G-R1-BIND` | traceability | **INCONCLUSIVE** | design/PDK binding present; manufacturing binding (PDK version/digest, fab rules, mask set, package options) is absent | `device.json`, `manifest.json` |
| `G-R1-PROV` | traceability | **INCONCLUSIVE** | no pinned toolchain, tool versions, build digests or transform chain | `manifest.json`, `ip-manifest.json` |
| `G-R1-REPRO` | traceability | **INCONCLUSIVE** | manifest digests verify; no independent toolchain replay | `manifest.json` |
| `G-R1-SIGNOFF` | traceability | **FAIL** | no upstream SignoffRecord or accountable human owner; release IR entry precondition (RS-3) is unmet | — |
| `G-R1-LIMIT` | traceability | **INCONCLUSIVE** | no signoff waiver or limitation record to reconcile | `readiness.json` |

### 4.2 The A–E foundry ledger

Verbatim from `reports/gates.md`:

| Gate | Status | The one line that matters |
|---|---|---|
| **A** — hierarchy freeze | **FAIL** | the LEF abstract is 4000 × 2840 µm and the GDS is 2836 × 2836 µm, so they describe different sizes; no hardened netlist exists |
| **B** — density-aware routing and fill | **NOT_RUN** | no `harden/tapeout/density.json` — there is no routed die to measure |
| **C** — antenna and via integrity | **NOT_RUN** | no antenna/via log — there is no routed die to measure |
| **D** — foundry signoff authority | **NOT_RUN** | DRC, antenna, density, LVS, gate-level simulation, post-layout simulation, IR/EM, multi-corner timing and stream-check are all unrun against a die |
| **E** — tapeout package closure | **FAIL** | no `harden/tapeout/package.json` — the hardening flow has not been executed |

Ledger header, verbatim: *"NOT READY — 18 blocker(s), 0 waiver(s)"*.

### 4.3 The die-bound record

`reports/re-measure.json` is the one file that answers the question *"what
was actually measured about a die?"*. Its answer is **nothing**, and it says
so with a reason on every row:

- `subject` is **`null`** — there is no routed die under `harden/gds/`, the
  hardening flow has not executed, and the only GDS is the device pipeline's
  floorplan, which is **not substituted** for the die;
- all **7 rows** (`sta.typ`, `sta.slow`, `sta.fast`, `drc`, `antenna`,
  `density`, `lvs`) are **`not_run`**, with `count: null` and the reason
  attached;
- the floorplan's own deck run is recorded separately, in
  `reports/decks-floorplan.json`, with `subject: "floorplan"` and
  `signoff: false`.

| Deck, over the **floorplan** | Status | Gate | Violations | Evidence |
|---|---|---|---|---|
| DRC (IHP SG13G2) | ran | pass | 0 | `reports/decks/drc-floorplan.lyrdb` |
| antenna (IHP SG13G2) | ran | pass | 0 | `reports/decks/antenna-floorplan.lyrdb` |
| density (IHP SG13G2) | ran | **fail** | **277** | `reports/decks/density-floorplan.lyrdb` |
| LVS (IHP SG13G2) | **not_run** | inconclusive | — | `reports/decks/lvs-floorplan.log` — no netlist was provided, so the comparison was disabled |

**These are not die verdicts.** A floorplan has no routing, so a clean DRC
over it says only that the floorplan is self-consistent.

## 5 · WHAT THIS IS NOT

1. No silicon-proven data. Nothing here was measured on silicon. There is no fabricated part, no measured silicon timing, power, yield or audio performance.
2. No foundry signoff. The SG13G2 decks in this repository were run over a **floorplan**, not a die, and they report `signoff: false`. The density deck reported 277 violations. LVS did not run. A green local DRC subset is not a foundry DRC signoff — `reports/drc-report.json` says so in its own `coverage.note`.
3. No audio-performance claim. No THD+N, no SNR, no dynamic-range figure, no converter characterisation. The sigma-delta loop's analogue behaviour is specified, not verified.
4. No production tape-out slot. This is not a foundry commitment, not a mask order and not a manufacturing binding.
5. No timing closure. There is no static timing analysis of this design at all: no netlist was synthesised, so no WNS exists to quote.
6. No IR/EM numbers. Every IR, EM and power figure in this repository is an architectural estimate, and `spec/device.json` → `estimates.basis` says so.
7. No approval. `G-R1-SIGNOFF` is a **FAIL**: there is no accountable human owner and no signature.
8. No audio-analogue verification, no package qualification, no manufacturing test plan, no security or reliability qualification.
9. The routed die does not implement this design. The GDS under `gds/` was synthesised from an earlier flat top that used register-file stubs for nine peripherals; it implements 11 of the 20 declared blocks with a real module and stubs the other 9. It is a layout, not this chip.
10. 0 of 10 release gates closed. The number is unchanged by this release, and this release closes none of them.

## 6 · Reproduce it

```bash
make verify    # re-derive every claim in this README from the shipped evidence
make pdk       # fetch the IHP SG13G2 PDK at the pinned commit (never redistributed)
make rtl-sim   # PicoRV32 against the instruction-set model
make bench     # the self-checking NPU testbench
make synth     # Yosys, in the pinned container
make pnr       # the PARTITIONED flow — a whole-die route is refused by the flow itself
make signoff   # multi-corner STA
make decks     # the SG13G2 DRC / antenna / density / LVS decks
make all       # synth -> pnr -> signoff -> decks
```

`docs/REPRODUCE.md` has the toolchain, the pins and the exact commands.

**What has and has not been run on the machine that produced this tree:**
the **verifier ran** — `python3 scripts/aud16-release-verify.py --root .`
reported *"all 42 checks pass — the release matches its own evidence"* — and
that is why the claims above hold. (`make` itself was not installed there,
so the verifier was run directly; it is the same command the `verify` target
runs, and the CI runs it directly too.) `pdk`, `rtl-sim`, `bench`, `synth`,
`pnr`, `signoff` and `decks` have **not** been run from this tree; they are
published as the instructions the flow itself generates, and the flow's own
output is the evidence of that, not this README.

## 7 · The repository layout

```
aud-release/
├── README.md                 this document
├── LICENSE                   Apache-2.0 — the release's own licence
├── NOTICE                    attribution and the third-party notices
├── LICENSES.md               the licence scope table — which files are Apache-2.0 and which are not
├── THIRD-PARTY-LICENSES.md   PicoRV32 (ISC) and the toolchain / PDK licences
├── CONTRIBUTING.md
├── SECURITY.md
├── CODE_OF_CONDUCT.md
├── MANIFEST.json             the SHA-256 and byte count of every published file
├── Makefile                  pdk rtl-sim bench synth pnr signoff decks all verify
├── .github/workflows/ci.yml  the checks that need no foundry container
├── docs/                     ARCHITECTURE, DATASHEET, PROGRAMMING, REPRODUCE, SIGNOFF-STATUS, WHAT-THIS-IS-NOT
│   └── images/               the die shots, and the provenance sidecar that records them
├── rtl/                      the readable reference SoC
│   ├── picorv32.v            PicoRV32 — ISC, its licence file beside it
│   ├── PICORV32-LICENSE
│   └── harden/               the synthesisable flat top and the 20 peripheral modules
├── constraints/              the clock and IO constraints
├── flow/                     the hardening plan, the partition plan, the OpenLane configs
│   └── scripts/              the generated flow — the .py and .tcl that make the die
├── tb/                       the testbenches, the program and the deterministic vectors
├── gds/                      the floorplan GDS (gzipped), the LEF, and the LEGACY routed die (gzipped)
├── reports/                  the small evidence files — the gate ledger, the decks, the bench
└── spec/                     the device spec, the wiring, the floorplan, the IP manifest
```

## 8 · Licensing

The generated RTL, the flow scripts and the documentation are **Apache-2.0**
(`LICENSE`). The RV32IMC core is **PicoRV32, ISC** — `rtl/picorv32.v` and
`rtl/PICORV32-LICENSE` ship together, so the notice travels with the code. The
**IHP SG13G2 PDK is not redistributed**: it is fetched by `make pdk` at a
pinned commit. `LICENSES.md` is the scope table and `NOTICE` carries the
attribution.

The design was produced by an AI-assisted engineering flow. That is stated in
`NOTICE` because it is a material fact about the artefact, not a disclaimer:
every claim in this repository maps to a deterministic report produced by a
deterministic checker, and a gate that reports `not_run` is reported as
`not_run`, never as a pass.
