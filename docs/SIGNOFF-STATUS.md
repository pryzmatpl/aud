# Sign-off status — PRIZM AUD16

**This file is the release's own ledger, rendered from
`reports/tapeout-readiness.json` at build time.** `make verify` re-derives the
counts from that file and fails if this document disagrees with them. A
hand-written table would be a claim the verifier could not check; a generated
one cannot drift.

## The standing position

| | |
|---|---|
| Release gates closed | **0 of 10** |
| Release ledger | 28 gates — 9 pass, 1 fail, 16 inconclusive, 2 not applicable |
| Foundry ledger (A–E) | **NOT READY — 18 blockers, 0 waivers** |
| Die-bound measurements | **none** — there is no routed die |
| Tape-out ready | **no** |
| Accountable human owner | **none** — `G-R1-SIGNOFF` is a FAIL |

The release-gate figure is the repository's standing phrase and it is
**unchanged by this release**. This release closes none of those gates.

## The release ledger, row by row

Every row is the ledger's own verdict, its own reason, and its own evidence
path. The evidence path names a file **inside this repository**.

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
| `G-R1-PKG` | manufacturability | **INCONCLUSIVE** | LEF floorplan present; the DEF is not shipped; no package/assembly/test-access evidence | `gds/photonip_aud16.lef`, `spec/floorplan.json` |
| `G-R1-BIND` | traceability | **INCONCLUSIVE** | design/PDK binding present; manufacturing binding (PDK version/digest, fab rules, mask set, package options) is absent | `device.json`, `manifest.json` |
| `G-R1-PROV` | traceability | **INCONCLUSIVE** | no pinned toolchain, tool versions, build digests or transform chain | `manifest.json`, `ip-manifest.json` |
| `G-R1-REPRO` | traceability | **INCONCLUSIVE** | manifest digests verify; no independent toolchain replay | `manifest.json` |
| `G-R1-SIGNOFF` | traceability | **FAIL** | no upstream SignoffRecord or accountable human owner; release IR entry precondition (RS-3) is unmet | — |
| `G-R1-LIMIT` | traceability | **INCONCLUSIVE** | no signoff waiver or limitation record to reconcile | `readiness.json` |

### Reading the verdicts

- **PASS** — the check ran and its evidence is in this repository.
- **FAIL** — the check ran and the design did not meet it. There is exactly
  one: `G-R1-SIGNOFF`, which is a **human precondition**, not a defect to fix
  in the RTL. It stays a FAIL until an accountable human owner signs.
- **INCONCLUSIVE** — the evidence is absent, so the question is unanswerable.
  An inconclusive gate is **not** a soft pass and **not** a soft fail. It is
  an unanswered question, and this release does not answer any of them.
- **NOT_APPLICABLE** — the device declares no such obligation (no thermal
  envelope, no workload model). The absence of an obligation, not a pass.

## The A–E foundry ledger

Verbatim from `reports/gates.md`:

| Gate | Status | The one line that matters |
|---|---|---|
| **A** — hierarchy freeze | **FAIL** | the LEF abstract is 4000 × 2840 µm and the GDS is 2836 × 2836 µm, so they describe different sizes; no hardened netlist exists |
| **B** — density-aware routing and fill | **NOT_RUN** | no `harden/tapeout/density.json` — there is no routed die to measure |
| **C** — antenna and via integrity | **NOT_RUN** | no antenna/via log — there is no routed die to measure |
| **D** — foundry signoff authority | **NOT_RUN** | DRC, antenna, density, LVS, gate-level simulation, post-layout simulation, IR/EM, multi-corner timing and stream-check are all unrun against a die |
| **E** — tapeout package closure | **FAIL** | no `harden/tapeout/package.json` — the hardening flow has not been executed |

Ledger header, verbatim: *"NOT READY — 18 blocker(s), 0 waiver(s)"*.

## The die-bound record — what was measured about a die

`reports/re-measure.json` is the record that answers *"what was actually
measured about a die?"*. Its answer is **nothing**:

- `subject` is **`null`** — there is no routed die under `harden/gds/`; the
  hardening flow has not executed; the only GDS is the device pipeline's
  floorplan, and it is **not substituted** for the die;
- all **7 rows** — `sta.typ`, `sta.slow`, `sta.fast`, `drc`, `antenna`,
  `density`, `lvs` — are **`not_run`**, with `count: null` and the reason
  attached.

| Deck, over the **floorplan** | Status | Gate | Violations | Evidence |
|---|---|---|---|---|
| DRC (IHP SG13G2) | ran | pass | 0 | `reports/decks/drc-floorplan.lyrdb` |
| antenna (IHP SG13G2) | ran | pass | 0 | `reports/decks/antenna-floorplan.lyrdb` |
| density (IHP SG13G2) | ran | **fail** | **277** | `reports/decks/density-floorplan.lyrdb` |
| LVS (IHP SG13G2) | **not_run** | inconclusive | — | `reports/decks/lvs-floorplan.log` |

`reports/decks-floorplan.json` carries `"subject": "floorplan"` and
`"signoff": false` on every deck, and
`reports/density-floorplan.json` carries the same. **A floorplan measurement
is not a measurement of a signoff die.**

## Design defects and flow defects, separated

Two classes of open item need different fixes and different owners, so they
are named separately rather than lumped into one list.

### Design defects — the design does not yet meet a requirement

| Defect | Evidence |
|---|---|
| The hardening flow has never been executed on this design, so there is no netlist, no placed-and-routed die, and no STA | `reports/re-measure.json` — all 7 rows `not_run` |
| The die's abstract and its rendering describe **different sizes** (LEF 4000 × 2840 µm; GDS 2836 × 2836 µm) | `reports/gates.md` Gate A |
| The legacy routed die is **1350 µm taller** than the hardening plan says | `gds/README.md`; `flow/hardening-plan.json` → `die` |
| The floorplan's density deck found **277 violations** | `reports/decks/density-floorplan.lyrdb` |

### Flow defects — the tooling's own behaviour, not the layout's

| Defect | Evidence |
|---|---|
| The local DRC subset reports 0 violations where the foundry deck over the same drawing reports 277 — the subset covers 4 rule families and says so itself | `reports/drc-report.json` → `coverage.notCovered`; `reports/decks-floorplan.json` → `differsFrom` |
| The die subject is ambiguous to a naive reader: a floorplan measurement can be mistaken for a die verdict | `reports/decks-floorplan.json` → `subject`, `signoff` |

## What is NOT claimed

The full list is in `docs/WHAT-THIS-IS-NOT.md`, and it is reproduced in
`README.md` §5 and in `NOTICE`. In short: no silicon-proven data, no foundry
signoff, no audio-performance figure, no production tape-out slot, no timing
closure, no IR/EM number, no approval, and **0 of 10 release gates closed**.
