# Licences

This repository is **Apache-2.0** throughout, with **one** component under its
own licence. The exception is declared here rather than assumed, because an
undeclared licence in a published tree is a licence bug that a reader can
only find by reading every file.

`NOTICE` carries the attribution, and `THIRD-PARTY-LICENSES.md` carries the
full third-party inventory with its citations.

## The scope table

| Path | Licence | Who holds it | Where the terms are |
|---|---|---|---|
| `rtl/**/*.sv`, `rtl/**/*.svh` (except `rtl/picorv32.v`) | Apache-2.0 | PRIZM | `LICENSE` |
| `rtl/picorv32.v` | **ISC** | Claire Xenia Wolf (PicoRV32) | `rtl/PICORV32-LICENSE` |
| `rtl/PICORV32-LICENSE` | **ISC** | Claire Xenia Wolf (PicoRV32) | itself — it is the licence |
| `rtl/harden/**` | Apache-2.0 | PRIZM | `LICENSE` |
| `tb/**` | Apache-2.0 | PRIZM | `LICENSE` |
| `constraints/**` | Apache-2.0 | PRIZM | `LICENSE` |
| `flow/**` (the configs, the plans and the generated scripts) | Apache-2.0 | PRIZM | `LICENSE` |
| `spec/**` | Apache-2.0 | PRIZM | `LICENSE` |
| `reports/**` | Apache-2.0 | PRIZM | `LICENSE` |
| `gds/photonip_aud16_floorplan.gds.gz`, `gds/photonip_aud16.lef` | Apache-2.0 | PRIZM | `LICENSE` |
| `gds/photonip_aud16_legacy_routed.gds.gz` | Apache-2.0 | PRIZM | `LICENSE` |
| `docs/**`, `README.md`, `MANIFEST.json`, `Makefile` | Apache-2.0 | PRIZM | `LICENSE` |
| the **IHP SG13G2 PDK** | Apache-2.0 (IHP PDK Authors) | IHP GmbH | **not redistributed** — see below |

## The two components that are not ours

### PicoRV32 — ISC

`rtl/picorv32.v` is PicoRV32, the RV32IMC core. It is **ISC**, © 2015–2021
Claire Xenia Wolf. The licence text is `rtl/PICORV32-LICENSE`, and it ships
**beside the code** so the notice travels with the file it governs.

`rtl/rv32imc_core.sv` is **not** a core. It is a 256-line shim that wraps
PicoRV32's native memory port in AXI4-Lite, and it is Apache-2.0 because it
is part of this project.

### The IHP SG13G2 PDK — fetched, never redistributed

The PDK is **Apache-2.0** (Copyright 2025 IHP PDK Authors), but **this
repository does not contain it and does not redistribute it**. The tree
carries the **pin** — commit `5e6d592e4002946a4616f798c357f0f3c06cf3b6` — and
the `make pdk` target fetches it into `$OPENLANE_PDK_ROOT` (default
`$HOME/.volare`).

The PDK's own files carry their own licences, and some of them are not
Apache-2.0. That is why the PDK is fetched rather than vendored: a vendored
copy would need to carry the whole licence inventory of a kit this project
does not own.

## The toolchain

The flow runs inside a pinned container,
`ghcr.io/tinytapeout/openlane2:ihp-v3.0.0.dev23`
(`sha256:0f09f8ac9da2c6a31595c8eb07de27844a2efd8a172ee28fe9b52ae2b86c9035`),
which carries Yosys, OpenROAD and KLayout. Their licences are the toolchain's
own; the container image is not redistributed here either.

## A note on `spec/ip-manifest.json`

`spec/ip-manifest.json` is the **one** file in this repository that is
corrected rather than copied verbatim from the run it came from. The run's
own copy describes the core as an unpinned external choice — `"pinned":
false`, and a licence reading *"choose a permissively licensed core and
record it here"*. That was true of the **run**, before a core had been
selected. This repository **ships** the core — PicoRV32, ISC, vendored at
`rtl/picorv32.v`, with its SHA-256 bound in `MANIFEST.json` — so the tree's
copy records what is actually shipped. The file explains the difference in
its own `core.note`.

## How to check this

```bash
make verify
```

`make verify` checks that `LICENSE`, `NOTICE`, `LICENSES.md` and
`THIRD-PARTY-LICENSES.md` are present, that PicoRV32 is named as ISC, and
that `rtl/picorv32.v` and `rtl/PICORV32-LICENSE` both ship. It also scans the
whole tree for credential-shaped material.
