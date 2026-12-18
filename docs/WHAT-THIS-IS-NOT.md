# WHAT THIS IS NOT

This file is a list of things a reader of this repository **must not infer**.
It is not a disclaimer paragraph and it is not boilerplate: each entry below
is a claim someone could reasonably make after reading the README, and this
repository refuses all of them.

The identical list appears in `README.md` §5 and in `NOTICE`. `make verify`
checks that all three copies are present and identical, so a reader who finds
one of them gets the same boundary whichever they read.

---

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

---

## Why each one is here

### 1 — No silicon-proven data

The bench in `reports/bench-report.json` is a **functional instruction-set
model** of the CPU and a behavioural NPU. It is not an RTL simulation, not a
gate-level simulation, and not silicon. `reports/simulation.json` says so in
its own `notes`: *"Functional RV32I ISS + behavioural NPU. It is not an RTL,
gate-level or timing simulation."*

### 2 — No foundry signoff

This is the entry most likely to be over-read, so the mechanism is named.
`reports/decks-floorplan.json` carries `"subject": "floorplan"` and
`"signoff": false` on every deck row, and `reports/density-floorplan.json`
carries the same. `reports/re-measure.json` — the die-bound record — has
`subject: null` and **all seven rows `not_run`**, because there is no routed
die to measure.

The floorplan's DRC and antenna decks reporting 0 violations is **not** a
clean bill of health: a floorplan has no routing, so there is nothing for the
routing rules to catch. The density deck's 277 violations are the honest
signal, and they are about the floorplan.

### 3 — No audio-performance claim

`spec/device.json` → `compatibility.notClaimed` states the boundary of the
audio path in the specification itself. The sigma-delta converters are
specified as behavioural models; their analogue loop behaviour — the part that
determines THD+N — is not simulated, not measured, and not characterised.

### 4 — No production tape-out slot

`G-R1-PKG`, `G-R1-BIND` and `G-R1-YIELD` are all **INCONCLUSIVE**. There is no
package, no manufacturing binding and no yield model in this repository.

### 5 — No timing closure

There is a design note in this repository's history that quotes a slow-corner
WNS of **−7.2264 ns**. **That number is not in this release**, because it was
measured against a netlist that this design does not describe, and no STA
exists for this design at all. `reports/re-measure.json` says
`sta.typ`, `sta.slow` and `sta.fast` are `not_run` with the reason *"no
routed die"*.

### 6 — No IR/EM numbers

`spec/device.json` → `estimates.basis` says the power figures are
*"Architectural estimate"* and *"Not characterised, not extracted, not
signoff"*. The NPU's 3.2 peak GOPS and 29.09 GOPS/W are the same kind of
number: modelled from the declared array's shape, not extracted.

### 7 — No approval

`G-R1-SIGNOFF` reads *"no upstream SignoffRecord or accountable human
owner; release IR entry precondition (RS-3) is unmet"*. A name typed into a
JSON file is not an approval, and no approval is claimed.

### 8 — No qualification of any kind

There is no manufacturing test plan, no coverage report, no threat model, no
reliability qualification and no package qualification in this repository. The
corresponding gates are INCONCLUSIVE, not PASS.

### 9 — The die is not this chip

This is the one that needs the most care, because the file is a real GDS of a
real die on a real process.

The routed die was synthesised from an **earlier** version of the flat top
that used `photonip_axi_regfile_flat` stubs in place of nine real
peripherals. It instantiates **12 distinct modules** where this design
instantiates **20**. The difference is recorded in `MANIFEST.json` →
`routedDie.blocksImplemented` and `routedDie.because`, and in `gds/README.md`.

The die is published because a layout is useful evidence — it shows the
process, the scale and the flow — and because hiding it would misrepresent
what was measured. It is published **as a layout**, with the fact attached.

### 10 — 0 of 10 release gates closed

The ledger in `reports/tapeout-readiness.json` has 28 gates: 9 pass, 1 fail,
16 inconclusive, 2 not applicable. The 15 `G-R1-*` gates among them are the
release-gate family, and **none** of them is closed — the one FAIL is a human
precondition, and the other 14 are inconclusive. The standing phrase is
"0 of 10 release gates closed", and this repository does not change it.

---

## What this repository DOES establish

The boundary above is not a way of saying "nothing here is real". These
things are measured, in this repository, and re-derived by `make verify`:

| Established | Evidence |
|---|---|
| The design declares 20 blocks, 75 wires, 42 pads, 18 memory regions | `spec/device.json` |
| The emitted flat top instantiates **20 distinct real modules** for those 20 blocks, with **0** register-file stubs | `rtl/harden/photonip_aud16_flat.sv` |
| The functional bench passes **4 of 4** vectors with 2 989 cycles | `reports/bench-report.json` |
| The layout is self-consistent under the local DRC subset's 4 rule families | `reports/drc-report.json` |
| The SG13G2 DRC and antenna decks find **0** violations on the floorplan, and the density deck finds **277** | `reports/decks-floorplan.json` |
| The floorplan die is **2836 × 2836 µm**, the LEF abstract is **4000 × 2840 µm**, and the legacy routed die is **4000 × 4190 µm** | `reports/interface-freeze.json`, `gds/README.md` |
| Every published file's SHA-256 recomputes | `MANIFEST.json`, `make verify` |
| The PDK is pinned at commit `5e6d592e…` and the toolchain at a container digest | `MANIFEST.json` → `pdk`, `toolchain` |

That is a real, useful, **local-verified** design with an **honest** status.
It is not a tape-out, and this repository says so everywhere it matters.
