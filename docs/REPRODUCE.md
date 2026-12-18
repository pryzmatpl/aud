# Reproduce it

Everything here is a command. This document says what each command needs,
what it produces, and — where it matters — **whether it has been run**.

> **The honesty rule of this repository.** A target that has not been run says
> so. A target that needs a foundry container or a PDK says so and exits
> non-zero with a named reason, rather than pretending to have produced a
> result. `make verify` is the only target that has been run on the machine
> that produced this tree, and it is the one that proves the README's claims.

---

## 1 · What has and has not been run

| Target | Has it been run? | What that means |
|---|---|---|
| `make verify` | **the verifier ran** — but **not through `make`** | see the note below. Every claim in `README.md` is re-derived from the shipped evidence |
| `make pdk` | no | the PDK was staged on the producing machine by another route |
| `make rtl-sim` | no | `L-RTL-SIM` is INCONCLUSIVE; `reports/rtl-sim-report.json` is absent |
| `make bench` | no | the *functional ISS* bench passed 4/4; the *RTL* bench has not been run |
| `make synth` | no | there is no netlist in this repository |
| `make pnr` | no | there is no routed die **of this design** in this repository |
| `make signoff` | no | there is no STA in this repository |
| `make decks` | partially | the SG13G2 decks ran **over the floorplan**, not over a die |
| `make all` | no | it is the sequence of the four above |

> **`make` was not installed on the machine that produced this tree.** The
> verifier ran **directly** — `python3 scripts/aud16-release-verify.py --root .`
> — and reported *"all 42 checks pass — the release matches its own
> evidence"*. That is the exact command the `verify` target runs, and it is
> also what the CI workflow runs, so the CI does not need `make` either.
> What has **not** been exercised is `make`'s own dispatch of the target.

**The deck run is the interesting one.** `reports/decks-floorplan.json`
records a real execution of the SG13G2 DRC, antenna, density and LVS decks
in the KLayout container, against the PDK tree pinned at the commit below.
Its `"subject": "floorplan"` and `"signoff": false` are what make it honest:
**it is not a die verdict**, and `reports/re-measure.json` keeps the die's own
rows at `not_run`.

## 2 · The pins

| | |
|---|---|
| PDK | `ihp-sg13g2` at commit `5e6d592e4002946a4616f798c357f0f3c06cf3b6` |
| Flow container | `ghcr.io/tinytapeout/openlane2:ihp-v3.0.0.dev23` |
| Container digest | `sha256:0f09f8ac9da2c6a31595c8eb07de27844a2efd8a172ee28fe9b52ae2b86c9035` |
| KLayout deck container | `photonip/openlane2:ihp-v3.0.0.dev23-klayout` |
| Yosys | `0.46+e97731b9dda91fa5fa53ed87df7c34163ba59a41` |
| OpenROAD | `87af90f72f3f9be1fdfa1d886f0dd8d8b8f34694` |
| KLayout | `0.29.10` (the deck runner measured `0.30.14` inside the container) |

The pins live in three places and they agree: `MANIFEST.json` → `pdk` and
`→ toolchain`, `flow/hardening-plan.json` → `pdk`, and the `Makefile`'s
variables at the top.

## 3 · The PDK is fetched, never redistributed

```bash
make pdk
```

which runs:

```bash
ciel enable --pdk ihp-sg13 5e6d592e4002946a4616f798c357f0f3c06cf3b6
```

`ciel` installs into `$OPENLANE_PDK_ROOT` (default `$HOME/.volare`). The PDK
is **not** in this repository and **must not** be added to it — it is
Apache-2.0, but some of its files carry other licences, and a vendored copy
would misrepresent the kit's own inventory. See `THIRD-PARTY-LICENSES.md`.

If `ciel` is not installed, `make pdk` prints the command and exits **2**.

## 4 · The functional checks

### `make verify` — the one that matters

```bash
make verify
```

which is:

```bash
python3 scripts/aud16-release-verify.py --root .
```

Needs only `python3`. It re-derives, from the files in this repository:

1. every `MANIFEST.json` digest and byte count;
2. that the manifest **covers the tree** — an unlisted file is a failure;
3. that no published file exceeds 90 MiB, and that no `.odb`, `.def`,
   `.spef` or `.sdf` shipped;
4. that the gzipped die decompresses to the digest the manifest records;
5. that the gate counts in `README.md` and `docs/SIGNOFF-STATUS.md` equal the
   counts re-derived from `reports/tapeout-readiness.json`, and that both
   list every gate;
6. that the standing figure **0 of 10** is still stated;
7. that `G-R1-SIGNOFF` is still a **FAIL**;
8. that the die-bound record still has `subject: null` and all seven rows
   `not_run`;
9. that the bench verdict re-derives from `reports/bench-report.json`;
10. that the block count re-derives from `spec/device.json` and the flat
    top's module count from `rtl/harden/photonip_aud16_flat.sv`;
11. that the exclusion list is present, and **identical**, in `README.md`,
    `NOTICE` and `docs/WHAT-THIS-IS-NOT.md`;
12. that the licence files are present and PicoRV32 is named as ISC;
13. that no credential-shaped material is anywhere in the tree.

It prints a table — every claim, its source, `OK` or `MISMATCH` — and exits
non-zero on the first disagreement. **It never trusts the README.**

### `make rtl-sim` and `make bench`

Both need **Icarus Verilog**, which this repository does not redistribute.
Both print the exact command and exit **2** when the simulator is absent.

```bash
make rtl-sim   # iverilog -g2012 -o sim.vvp rtl/picorv32.v tb/tb_rv32imc_core.sv && vvp sim.vvp
make bench     # iverilog -g2012 -o tb.vvp rtl/photonip_aud16_axi_if.sv … tb/tb_photonip_aud16.sv && vvp tb.vvp
```

## 5 · The flow

```bash
make synth     # Yosys, in the pinned container
make pnr       # the PARTITIONED place-and-route
make signoff   # multi-corner STA
make decks     # the SG13G2 decks
make all       # synth -> pnr -> signoff -> decks
```

Each of these needs the PDK (`make pdk`) and `docker`. Each exits **2** with
a named reason when either is missing.

### `make synth`

Runs `flow/scripts/synth.sh` — the flow's own synthesis driver, shipped
verbatim in `flow/scripts/`. It synthesises the **flat top**
(`rtl/harden/photonip_aud16_flat.sv`), not the reference tree.

The synthesis also writes `harden/netlist/top_hier.json`, the hierarchy
artefact the block-coverage gate reads. **Without it the coverage gate is
`inconclusive`, not a count** — the gate refuses to answer the question from
a flattened netlist, because a flattened netlist cannot distinguish an
instance from a wire name.

### `make pnr` — the partitioned flow is mandatory

The flow's own `flow/scripts/budget.py` **refuses a whole-die route** and
mandates the partitioned plan (`flow/partition-plan.json`). The target runs
`flow/scripts/run.sh partitioned`.

The plan is a **2 × 3 grid = 6 partitions** (`gridRows: 2`, `gridColumns: 3`),
with **56 boundary crossings**. Its own budget, in
`flow/hardening-plan.json` → `partition.budget`:

| | |
|---|---|
| Partitions | 6 |
| Per partition | 4 659 s, 3 682 MB peak |
| Boundary route | 1 720 s |
| Concurrency | 1 (the budget's own decision) |
| Total | **28 017 s ≈ 7.78 h** |
| Peak memory | **3 682 MB ≈ 3.6 GB** |
| Available on the measured host | 41 306 MB, 24 cores |

**And then it checks the stitch**, because a partitioned run that did not
stitch is not a die:

- `harden/netlist/stitch-manifest.json` must exist;
- its `boundaryRouted` must be `true`.

If either fails, `make pnr` prints the fact and exits **non-zero**. It does
not report a die it did not stitch.

> **The die-size trap.** `flow/hardening-plan.json` says the die is 4000 ×
> **2840** µm, and the generated `flow/scripts/partitions/stitch.tcl` takes
> its height from the plan (`set die_h 2840`), so **a stitched die would be
> 2840 µm tall**. The **legacy** routed die on the producing machine is
> 4000 × **4190** µm, and the **LEF abstract** is 4000 × **2840** µm while
> the **rendered floorplan GDS** is 2836 × 2836 µm. Four numbers, one design.
> The audit's die-size check reads the physical-die file, so it can keep
> passing over a die that is 1350 µm short. **Resolve the die size before
> trusting the stitch.**

### `make signoff`

Runs `flow/scripts/run.sh signoff` over the corners `typ slow fast`, using
`flow/scripts/signoff_sta.tcl`. It produces the `reports/signoff_*.rpt` files
that this repository does **not** yet have.

### `make decks`

Runs the SG13G2 DRC, LVS, antenna and density decks in the KLayout container
against the run directory.

**The LVS deck needs a netlist to compare against.** Without one it reports
`not_run` with the reason *"No netlist was provided and --net_only was not
set"* — which is exactly what happened over the floorplan. Run `make synth`
first.

## 6 · The whole-die flow, for reference

The shipped `flow/scripts/run.sh` also supports a whole-die route. **Do not
use it**: the flow's own budget refuses it, and the partitioned plan is the
one the flow generates.

**Partitioned place-and-route has never completed a whole die on the machine
that produced this repository.** The partitioned scripts exist and are
shipped; a stitched die does not. `make pnr` is written so that this fact
shows up as a **failure**, not as a silent success.

## 7 · Reproducing the release tree itself

The tree was assembled from two PhotonIP runs by the release assembler in the
PhotonIP monorepo:

```
runs/aud16-release/                              the design and its evidence
runs/geehy-motor-portfolio/aud16/                the legacy routed die
```

The assembler writes `MANIFEST.json` last and excludes it from its own file
list, so the manifest is never self-referential. The published prose lives in
the monorepo as reviewable templates, so the published tree and the
reviewable source cannot drift.

## 8 · A note on what a re-run can and cannot reproduce

| Artefact | Re-runnable? | Why |
|---|---|---|
| the RTL, the flow scripts, the specs | **yes** — byte-identical | they are deterministic sources |
| the functional bench | **yes**, modulo wall-clock | `elapsedMs` is host-dependent; the checksums are not |
| the deck verdicts | **yes**, against the same PDK commit | the PDK is pinned; the container is pinned by digest |
| the routed die | **not yet** | the flow has not been executed on this design |
| the manifest digests of the evidence | **frozen** | the evidence carries the host it was measured on |

The last row is why the manifest is the contract rather than a rebuild: it
pins the bytes this repository publishes, so a reader can prove nothing was
edited between the run and the publication.
