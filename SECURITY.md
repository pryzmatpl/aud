# Security

## Reporting a vulnerability

**Please do not open a public issue for a security problem.**

Report it privately to the maintainers. Include:

- what the problem is, and where in the tree it lives (a path);
- how to reproduce it, ideally with a command;
- what an attacker gains.

We will acknowledge the report, and we will say whether we consider it in
scope.

## The scope of this repository

This is an **open hardware design**. Its "security surface" is not an API —
it is the RTL, the flow and the published evidence. So the things worth
reporting are:

| In scope | Why |
|---|---|
| a **backdoor** in the RTL — a hidden path that reads or writes memory the specification does not describe | it would defeat the design's own claim |
| a **secret or credential** committed to the tree | `make verify` scans for credential-shaped material, but a novel shape would slip past it |
| a **silently falsified measurement** — an evidence file edited so a gate reads better than the producer recorded | this repository's only value is that its numbers are true |
| a **licence problem** — third-party material whose licence is incompatible with Apache-2.0, or a component shipped without its notice | see `LICENSES.md` |
| an **unsafe construct** in the flow scripts — `eval`, a shell injection, a script that writes outside its directory | the flow runs on a contributor's machine |

## Out of scope

- **The absence of a security feature.** This design has no threat model, no
  secure boot, no memory protection unit and no side-channel countermeasures.
  `G-R1-SEC` is **INCONCLUSIVE** — *"no threat model, unintended-functionality
  analysis, side-channel or key-handling evidence"* — and that is a **stated
  limitation**, not a hidden defect. See `docs/WHAT-THIS-IS-NOT.md`.
- **The absence of a sign-off.** `G-R1-SIGNOFF` is a FAIL by design until a
  human signs. That is the honest position, not a vulnerability.
- **A gate that reads `not_run`.** The flow has not been executed on this
  design; that is documented in `README.md` and `docs/SIGNOFF-STATUS.md`.
- **DoS or resource exhaustion in the flow scripts.** They are build tooling
  for a trusted designer, not a service.

## Why the "falsified measurement" row is in scope

It is unusual for a hardware repository to treat it as a security issue, and
it is here deliberately.

This repository's whole claim is that **its numbers are true** — that the
gate table is the ledger's own verdict, that `not_run` was not upgraded, that
the routed die under `gds/` is labelled as the different design it is. If a
measurement is edited so that the release looks better than the evidence,
then everything a reader concludes from this repository is wrong, and there
is no signal that would tell them.

`make verify` is the mitigation. It re-derives the claims from the evidence
rather than reading the prose. It cannot catch a measurement that was
*falsified at the source* — that is why the human review of the evidence is
the last line of defence, and why an edit to `reports/` is treated as a
security-class change.

## The core and the PDK

- The RV32IMC core is **PicoRV32** (ISC), vendored at `rtl/picorv32.v` with
  its licence beside it. Report a vulnerability in PicoRV32 **upstream** at
  <https://github.com/YosysHQ/picorv32>, not here.
- The **IHP SG13G2 PDK is not in this repository**. It is fetched by commit.
  Report a problem with the PDK to IHP.

## The published tree's own hygiene

`make verify` checks, on every run:

- no `.odb`, `.def`, `.spef` or `.sdf` shipped — these are tool databases
  and intermediates, not evidence;
- no published file over 90 MiB;
- no credential-shaped material anywhere in the tree;
- that every published file's digest matches `MANIFEST.json`, and that the
  manifest covers the tree completely.

Run it before you publish anything, and before you trust anything.
