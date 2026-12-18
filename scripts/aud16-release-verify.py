#!/usr/bin/env python3
"""Re-derive every published claim of the AUD16 release from the shipped evidence.

``make verify`` runs this. It **never trusts the README**: every number it
checks is re-derived from a file inside the published tree, and a disagreement
is a failure. That is the whole point of the check — a release whose README
drifts from its evidence is worse than no release, because the README is what
a reader believes.

What it checks, in order:

1.  every file listed in ``MANIFEST.json`` is present, and its SHA-256 and
    byte count recompute;
2.  the manifest **covers the tree** — a published file that the manifest
    does not name is a failure, so the manifest cannot silently miss an
    artefact;
3.  no published file exceeds the 90 MiB ceiling, and no ``.odb``/``.def``/
    ``.spef``/``.sdf`` intermediate shipped;
4.  the GDS is published **gzipped** and its uncompressed digest matches the
    manifest's record of the measured die;
5.  the gate counts in ``README.md`` and ``docs/SIGNOFF-STATUS.md`` equal the
    counts re-derived from ``reports/tapeout-readiness.json``;
6.  the release-gate figure is the standing one, **0 of 10**;
7.  the ``G-R1-SIGNOFF`` row is still a FAIL — a release that quietly
    upgraded it is claiming an approval nobody gave;
8.  the die-bound record (``reports/re-measure.json``) still says what it
    said: ``subject: null`` and all seven rows ``not_run``;
9.  the bench verdict re-derives from ``reports/bench-report.json``;
10. the block count re-derives from ``spec/device.json``, and the flat top's
    instantiated module count re-derives from ``rtl/harden/photonip_aud16_flat.sv``;
11. the "WHAT THIS IS NOT" list is present in all three places it must be,
    and the excluded-claim sentences are verbatim;
12. the licence files are present and PicoRV32 is named as ISC;
13. no credential-shaped material is in the tree;
14. the die shots are shipped, every published picture is named by the
    sidecar, every shot's digest recomputes, and the routed shots say they
    are the LEGACY die.

Exit codes: 0 all checks pass, 1 a check failed, 2 environment error.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import re
import sys
from pathlib import Path

MAX_PUBLISHED_FILE_BYTES = 94_371_840  # 90 MiB
EXCLUDED_EXTENSIONS = {".odb", ".def", ".spef", ".sdf"}

# The three places the exclusion list must appear, and the sentences that
# must be in it verbatim. These are the claims a reader is most likely to
# over-read, so the release states them in three places and `verify` proves
# all three are present and identical.
REQUIRED_NOT_CLAIMED = [
    "No silicon-proven data.",
    "No foundry signoff.",
    "No audio-performance claim.",
    "No production tape-out slot.",
    "No timing closure.",
    "No IR/EM numbers.",
    "No approval.",
    "0 of 10 release gates closed.",
]

# Credential-shaped material. The patterns are the ones the XR64 release
# already uses; a match here is a release that must not be published.
CREDENTIAL_PATTERNS = [
    re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}"),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |PGP )?PRIVATE KEY-----"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"(?i)\b(?:api[_-]?key|secret[_-]?key|access[_-]?token)\s*[:=]\s*['\"][A-Za-z0-9/_+-]{16,}['\"]"),
]


class Report:
    """One table of checks: every claim, its source, and its verdict."""

    def __init__(self) -> None:
        self.rows: list[tuple[str, str, str, str]] = []

    def add(self, claim: str, source: str, verdict: str, detail: str = "") -> None:
        self.rows.append((claim, source, verdict, detail))

    def ok(self, claim: str, source: str, detail: str = "") -> None:
        self.add(claim, source, "OK", detail)

    def fail(self, claim: str, source: str, detail: str) -> None:
        self.add(claim, source, "MISMATCH", detail)

    @property
    def failed(self) -> int:
        return sum(1 for row in self.rows if row[2] != "OK")

    def print(self) -> None:
        width = max((len(row[0]) for row in self.rows), default=10)
        width = min(width, 74)
        print(f"{'CLAIM'.ljust(width)}  {'SOURCE'.ljust(46)}  VERDICT")
        print("-" * (width + 56))
        for claim, source, verdict, detail in self.rows:
            print(f"{claim[:width].ljust(width)}  {source[:46].ljust(46)}  {verdict}")
            if verdict != "OK" and detail:
                print(f"{' ' * width}  -> {detail}")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def strip_verilog_noise(source: str) -> str:
    """Remove Verilog attributes and comments.

    ``(* keep *)`` is an attribute, not a parenthesised expression, and a
    ``//`` inside a string literal is not a comment. The attribute form is
    stripped first because it contains the ``*)`` a naive comment stripper
    would then misread.
    """
    source = re.sub(r"\(\*[\s\S]*?\*\)", " ", source)
    source = re.sub(r"/\*[\s\S]*?\*/", " ", source)
    return re.sub(r"//[^\n]*", " ", source)


def module_name_before(before: str) -> str | None:
    """The module name that precedes a cell instantiation.

    A Verilog instantiation is ``module [#(params)] instance (ports)``, so the
    module name sits before the parameter group. Walking backwards from the
    instance name means stepping over that group — which needs **balanced**
    parentheses, because the parameter list itself contains calls
    (``#(.N(N), .ADDR_W(ADDR_W))``).
    """
    index = len(before)

    def skip_space() -> None:
        nonlocal index
        while index > 0 and before[index - 1].isspace():
            index -= 1

    skip_space()
    if index == 0:
        return None

    if before[index - 1] == ")":
        depth = 0
        while index > 0:
            character = before[index - 1]
            if character == ")":
                depth += 1
            elif character == "(":
                depth -= 1
                if depth == 0:
                    index -= 1
                    break
            index -= 1
        skip_space()
        if index > 0 and before[index - 1] == "#":
            index -= 1
            skip_space()

    end = index
    while index > 0 and (before[index - 1].isalnum() or before[index - 1] in "_$"):
        index -= 1
    if index == end:
        return None
    name = before[index:end]
    return name if name[0].isalpha() or name[0] == "_" else None


def count_flat_top_instances(text: str) -> tuple[int, int, int]:
    """The distinct instances, the distinct modules, and the stub count."""
    stripped = strip_verilog_noise(text)
    instances: set[str] = set()
    modules: set[str] = set()
    stubs = 0
    for match in re.finditer(r"\b(u_[A-Za-z0-9_$]+)\s*\(", stripped):
        module = module_name_before(stripped[: match.start()])
        if module is None:
            continue
        instances.add(match.group(1))
        modules.add(module)
        if module == "photonip_axi_regfile_flat":
            stubs += 1
    return len(instances), len(modules), stubs


def check_manifest(root: Path, report: Report) -> dict:
    """Checks 1–4: the manifest, the coverage, the ceiling, the GDS."""
    manifest_path = root / "MANIFEST.json"
    if not manifest_path.is_file():
        report.fail("MANIFEST.json is present", "MANIFEST.json", "the file is absent")
        return {}
    manifest = json.loads(manifest_path.read_text())
    report.ok("MANIFEST.json is present", "MANIFEST.json")

    listed = {entry["path"]: entry for entry in manifest.get("files", [])}
    mismatched: list[str] = []
    missing: list[str] = []
    for relative, entry in sorted(listed.items()):
        target = root / relative
        if not target.is_file():
            missing.append(relative)
            continue
        size = target.stat().st_size
        if size != entry["bytes"] or sha256_file(target) != entry["sha256"]:
            mismatched.append(relative)
    if missing:
        report.fail("every manifest file is present", "MANIFEST.json", f"{len(missing)} missing: {missing[:3]}")
    elif mismatched:
        report.fail("every manifest digest recomputes", "MANIFEST.json", f"{len(mismatched)} mismatched: {mismatched[:3]}")
    else:
        report.ok(f"all {len(listed)} manifest digests recompute", "MANIFEST.json")

    # Coverage: every file on disk is named by the manifest, except the
    # manifest itself (which is written last and is not self-referential).
    on_disk = {
        str(p.relative_to(root)).replace("\\", "/")
        for p in root.rglob("*")
        if p.is_file() and ".git" not in p.parts
    }
    on_disk.discard("MANIFEST.json")
    unlisted = sorted(on_disk - set(listed))
    if unlisted:
        report.fail("the manifest covers the tree", "MANIFEST.json", f"{len(unlisted)} unlisted: {unlisted[:3]}")
    else:
        report.ok("the manifest covers the tree", "MANIFEST.json")

    # The ceiling.
    oversized = [
        (relative, (root / relative).stat().st_size)
        for relative in sorted(on_disk)
        if (root / relative).stat().st_size > MAX_PUBLISHED_FILE_BYTES
    ]
    if oversized:
        report.fail("no published file exceeds 90 MiB", "MANIFEST.json", f"{oversized[:3]}")
    else:
        report.ok("no published file exceeds 90 MiB", "MANIFEST.json")

    # The excluded intermediates.
    leaked = sorted(relative for relative in on_disk if Path(relative).suffix.lower() in EXCLUDED_EXTENSIONS)
    if leaked:
        report.fail("no .odb/.def/.spef/.sdf shipped", "the tree", f"{leaked[:3]}")
    else:
        report.ok("no .odb/.def/.spef/.sdf shipped", "the tree")

    # The GDS: published gzipped, and the uncompressed digest matches.
    gds_path = root / "gds/photonip_aud16_legacy_routed.gds.gz"
    if not gds_path.is_file():
        report.fail("the routed die is published gzipped", "gds/", "the .gds.gz is absent")
    else:
        raw = gzip.decompress(gds_path.read_bytes())
        digest = hashlib.sha256(raw).hexdigest()
        expected = manifest.get("routedDie", {}).get("sha256")
        if digest == expected:
            report.ok("the gzipped die decompresses to the measured digest", "gds/photonip_aud16_legacy_routed.gds.gz")
        else:
            report.fail(
                "the gzipped die decompresses to the measured digest",
                "gds/photonip_aud16_legacy_routed.gds.gz",
                f"decompressed {digest[:16]} != manifest {str(expected)[:16]}",
            )
        if not any(Path(r).suffix.lower() == ".gds" for r in on_disk):
            report.ok("the die is not published uncompressed", "gds/")
        else:
            report.fail("the die is not published uncompressed", "gds/", "an uncompressed .gds is present")

    return manifest


def _gate_table_row(text: str, gate_id: str) -> dict[str, str] | None:
    """The rendered gate table's row for ``gate_id``, if the table has one.

    The rendered row is a markdown table row:

    | `G-R1-PKG` | manufacturability | **INCONCLUSIVE** | the reason | the evidence |

    The reason and the evidence are the LAST TWO cells, and a cell may
    itself contain a pipe escaped as ``\\|`` — so the split is done on the
    unescaped pipes only. The verdict is the cell that is wrapped in
    ``**``.
    """
    for line in text.split("\n"):
        stripped = line.strip()
        if not stripped.startswith("|"):
            continue
        # Split on pipes that are not escaped.
        cells = re.split(r"(?<!\\)\|", stripped)
        cells = [cell.strip() for cell in cells]
        if len(cells) < 6:
            continue
        # cells[0] is empty (the row starts with a pipe), cells[1] is the id.
        identifier = cells[1].strip("` ")
        if identifier != gate_id:
            continue
        verdict_cell = cells[3].strip()
        outcome = verdict_cell.strip("*").strip()
        reason = cells[4].replace("\\|", "|").strip()
        evidence = cells[5].replace("\\|", "|").strip()
        return {"outcome": outcome, "reason": reason, "evidence": evidence}
    return None


def check_gates(root: Path, report: Report) -> None:
    """Checks 5–8: the gate table, the release-gate figure, the die record."""
    readiness_path = root / "reports/tapeout-readiness.json"
    if not readiness_path.is_file():
        report.fail("the gate ledger is shipped", "reports/tapeout-readiness.json", "the file is absent")
        return
    readiness = json.loads(readiness_path.read_text())
    summary = readiness.get("summary", {})
    gates = readiness.get("gates", [])
    counts = {
        "pass": sum(1 for g in gates if g.get("outcome") == "pass"),
        "fail": sum(1 for g in gates if g.get("outcome") == "fail"),
        "inconclusive": sum(1 for g in gates if g.get("outcome") == "inconclusive"),
        "not_applicable": sum(1 for g in gates if g.get("outcome") == "not_applicable"),
    }
    for key, value in counts.items():
        if summary.get(key) != value:
            report.fail(
                f"the gate summary's {key} count re-derives",
                "reports/tapeout-readiness.json",
                f"summary says {summary.get(key)}, the gate list says {value}",
            )
        else:
            report.ok(f"the gate summary's {key} count re-derives", "reports/tapeout-readiness.json")

    # The README's gate table must state the same counts. The rendered form
    # is "N gates — P pass, F fail, I inconclusive, A not applicable".
    readme = (root / "README.md").read_text()
    signoff = (root / "docs/SIGNOFF-STATUS.md").read_text()
    expected_counts = (
        f"{summary.get('total', 0)} gates — {counts['pass']} pass, {counts['fail']} fail, "
        f"{counts['inconclusive']} inconclusive, {counts['not_applicable']} not applicable"
    )
    for name, text in (("README.md", readme), ("docs/SIGNOFF-STATUS.md", signoff)):
        if expected_counts in text:
            report.ok(f"{name} states the gate counts", name)
        else:
            report.fail(f"{name} states the gate counts", name, f"expected: {expected_counts}")

    # The gate table's own rows must be the ledger's rows, one for one.
    for name, text in (("README.md", readme), ("docs/SIGNOFF-STATUS.md", signoff)):
        missing = [gate["gate_id"] for gate in gates if f"`{gate['gate_id']}`" not in text]
        if missing:
            report.fail(f"{name} lists every gate", name, f"{len(missing)} absent: {missing[:3]}")
        else:
            report.ok(f"{name} lists all {len(gates)} gates", name)

    # The gate table's **reason text** must be the ledger's reason text.
    #
    # This is the check that catches a hand-edited table. Checking the gate
    # IDS and the counts is not enough: a row can name the right gate and
    # still carry a reason the ledger does not say — and a table that
    # disagrees with the evidence it claims to render is exactly the drift
    # this verifier exists to catch. (A published tree was caught doing this
    # on `G-R1-PKG`: the table said "the DEF is not shipped" while the
    # ledger it ships said "LEF/DEF floorplan present".)
    for name, text in (("README.md", readme), ("docs/SIGNOFF-STATUS.md", signoff)):
        drifted: list[str] = []
        for gate in gates:
            reason = gate.get("reason")
            if not reason:
                continue
            row = _gate_table_row(text, gate["gate_id"])
            if row is None:
                continue  # already reported by the "lists every gate" check
            if row["reason"] != reason:
                drifted.append(f"{gate['gate_id']}: table says {row['reason']!r}, ledger says {reason!r}")
        if drifted:
            report.fail(
                f"{name} states each gate's reason as the ledger does",
                name,
                f"{len(drifted)} row(s) drifted: {drifted[0][:120]}",
            )
        else:
            report.ok(f"{name} states each gate's reason as the ledger does", name)

    # The standing release-gate figure.
    for name, text in (("README.md", readme), ("docs/SIGNOFF-STATUS.md", signoff)):
        if "0 of 10" in text:
            report.ok(f"{name} states 0 of 10 release gates closed", name)
        else:
            report.fail(f"{name} states 0 of 10 release gates closed", name, "the phrase is absent")

    # G-R1-SIGNOFF must still be a FAIL.
    signoff_gate = next((g for g in gates if g.get("gate_id") == "G-R1-SIGNOFF"), None)
    if signoff_gate is None:
        report.fail("G-R1-SIGNOFF is present in the ledger", "reports/tapeout-readiness.json", "the gate is absent")
    elif signoff_gate.get("outcome") == "fail":
        report.ok("G-R1-SIGNOFF is still a FAIL", "reports/tapeout-readiness.json")
    else:
        report.fail(
            "G-R1-SIGNOFF is still a FAIL",
            "reports/tapeout-readiness.json",
            f"the ledger says {signoff_gate.get('outcome')}",
        )

    # The die-bound record: no routed die, so every row is not_run.
    remeasure_path = root / "reports/re-measure.json"
    if not remeasure_path.is_file():
        report.fail("the die-bound record is shipped", "reports/re-measure.json", "the file is absent")
        return
    remeasure = json.loads(remeasure_path.read_text())
    if remeasure.get("subject") is None:
        report.ok("the die-bound record names no subject die", "reports/re-measure.json")
    else:
        report.fail(
            "the die-bound record names no subject die",
            "reports/re-measure.json",
            "a subject is present — the record and the run disagree",
        )
    rows = remeasure.get("rows", [])
    not_run = [row for row in rows if row.get("status") == "not_run"]
    if rows and len(not_run) == len(rows):
        report.ok(f"all {len(rows)} die-bound rows are not_run", "reports/re-measure.json")
    else:
        report.fail(
            f"all {len(rows)} die-bound rows are not_run",
            "reports/re-measure.json",
            f"{len(rows) - len(not_run)} row(s) are not not_run",
        )


def check_numbers(root: Path, report: Report) -> None:
    """Checks 9–10: the bench, the block count, the flat top."""
    bench_path = root / "reports/bench-report.json"
    if not bench_path.is_file():
        report.fail("the bench report is shipped", "reports/bench-report.json", "the file is absent")
    else:
        bench = json.loads(bench_path.read_text())
        vectors = bench.get("vectors", [])
        passed = sum(1 for vector in vectors if vector.get("passed"))
        if bench.get("allPassed") is True and passed == len(vectors) and vectors:
            report.ok(f"the bench passes {passed}/{len(vectors)} vectors", "reports/bench-report.json")
        else:
            report.fail(
                f"the bench passes {passed}/{len(vectors)} vectors",
                "reports/bench-report.json",
                f"allPassed={bench.get('allPassed')}",
            )

    device_path = root / "spec/device.json"
    if not device_path.is_file():
        report.fail("the device spec is shipped", "spec/device.json", "the file is absent")
        return
    device = json.loads(device_path.read_text())
    blocks = len(device.get("blocks", []))
    report.ok(f"the device declares {blocks} blocks", "spec/device.json")

    flat_top_path = root / "rtl/harden/photonip_aud16_flat.sv"
    if not flat_top_path.is_file():
        report.fail("the flat top is shipped", "rtl/harden/photonip_aud16_flat.sv", "the file is absent")
        return
    text = flat_top_path.read_text()
    instances, modules, stubs = count_flat_top_instances(text)
    if stubs == 0 and modules == blocks:
        report.ok(f"the flat top instantiates {modules} distinct modules, 0 stubs", "rtl/harden/photonip_aud16_flat.sv")
    else:
        report.fail(
            f"the flat top instantiates {modules} distinct modules, 0 stubs",
            "rtl/harden/photonip_aud16_flat.sv",
            f"{stubs} stub(s), {modules} module(s) for {blocks} declared block(s)",
        )


def check_shots(root: Path, report: Report) -> None:
    """Check 14: the die shots, and the provenance of each.

    A picture is a **claim** about what the layout contains, so the shot
    sidecar is checked against the tree the same way every other claim is:

    - every shot the sidecar names is present, and its PNG digest recomputes;
    - every PNG in ``docs/images/`` is named by the sidecar, so a picture
      cannot be published without provenance;
    - each shot names a source file, and that source's digest is recorded;
    - the routed shots say they are the LEGACY die — a picture of a layout
      must not read as a picture of the design this release publishes.
    """
    sidecar_path = root / "docs/images/shots.json"
    if not sidecar_path.is_file():
        report.fail("the die shots are shipped", "docs/images/shots.json", "the sidecar is absent")
        return
    sidecar = json.loads(sidecar_path.read_text())
    shots = sidecar.get("shots", [])
    if not shots:
        report.fail("the die shots are shipped", "docs/images/shots.json", "the sidecar names no shot")
        return

    named: set[str] = set()
    for shot in shots:
        file_name = shot.get("file", "")
        named.add(file_name)
        png_path = root / "docs/images" / file_name
        if not png_path.is_file():
            report.fail(f"the shot {file_name} is shipped", "docs/images/", "the file is absent")
            continue
        digest = sha256_file(png_path)
        if digest != shot.get("pngSha256"):
            report.fail(
                f"the shot {file_name} matches its recorded digest",
                "docs/images/shots.json",
                f"{digest[:16]} != {str(shot.get('pngSha256'))[:16]}",
            )
        else:
            report.ok(f"the shot {file_name} matches its recorded digest", "docs/images/shots.json")

        if not shot.get("source") or not shot.get("sourceSha256"):
            report.fail(
                f"the shot {file_name} names its source",
                "docs/images/shots.json",
                "the source or its digest is absent",
            )
        else:
            report.ok(f"the shot {file_name} names its source", "docs/images/shots.json")

    on_disk = {
        p.name
        for p in (root / "docs/images").iterdir()
        if p.is_file() and p.suffix.lower() == ".png"
    }
    unlisted = sorted(on_disk - named)
    if unlisted:
        report.fail("every published picture is named by the sidecar", "docs/images/", f"{len(unlisted)} unlisted: {unlisted[:3]}")
    else:
        report.ok("every published picture is named by the sidecar", "docs/images/")

    # The routed shots must say what they are. A picture of the legacy layout
    # that reads as a picture of this design's die is the exact failure the
    # release contract exists to prevent.
    for shot in shots:
        file_name = shot.get("file", "")
        if not file_name.startswith("routed"):
            continue
        caption = " ".join(shot.get("caption", []))
        if "LEGACY" in caption:
            report.ok(f"the shot {file_name} says it is the legacy die", "docs/images/shots.json")
        else:
            report.fail(
                f"the shot {file_name} says it is the legacy die",
                "docs/images/shots.json",
                "the caption does not name the legacy die",
            )


def check_exclusions(root: Path, report: Report) -> None:
    """Checks 11–13: the exclusion list, the licences, the credentials."""
    readme = (root / "README.md").read_text()
    notice = (root / "NOTICE").read_text()
    not_this = (root / "docs/WHAT-THIS-IS-NOT.md").read_text()

    for sentence in REQUIRED_NOT_CLAIMED:
        missing = [name for name, text in (("README.md", readme), ("NOTICE", notice), ("docs/WHAT-THIS-IS-NOT.md", not_this)) if sentence not in text]
        if missing:
            report.fail(f"the exclusion list says: {sentence}", ", ".join(missing), "the sentence is absent")
        else:
            report.ok(f"the exclusion list says: {sentence}", "README.md, NOTICE, docs/WHAT-THIS-IS-NOT.md")

    # The three copies must be the same list, so a reader who reads one gets
    # the same boundary whichever they find.
    def sentences(text: str) -> list[str]:
        return [line.strip() for line in text.split("\n") if line.strip() and line.strip()[0].isdigit() and ". " in line.strip()[:4]]

    if sentences(readme) == sentences(not_this) == sentences(notice):
        report.ok("the three copies of the exclusion list are identical", "README.md, NOTICE, docs/WHAT-THIS-IS-NOT.md")
    else:
        report.fail(
            "the three copies of the exclusion list are identical",
            "README.md, NOTICE, docs/WHAT-THIS-IS-NOT.md",
            "the three lists differ",
        )

    for required in ("LICENSE", "NOTICE", "LICENSES.md", "THIRD-PARTY-LICENSES.md", "CONTRIBUTING.md", "SECURITY.md", "CODE_OF_CONDUCT.md"):
        if (root / required).is_file():
            report.ok(f"{required} is present", required)
        else:
            report.fail(f"{required} is present", required, "the file is absent")

    licence_text = (root / "LICENSES.md").read_text() + (root / "THIRD-PARTY-LICENSES.md").read_text()
    if "ISC" in licence_text and "PicoRV32" in licence_text:
        report.ok("PicoRV32 is named as ISC", "LICENSES.md, THIRD-PARTY-LICENSES.md")
    else:
        report.fail("PicoRV32 is named as ISC", "LICENSES.md, THIRD-PARTY-LICENSES.md", "the notice is absent")

    if (root / "rtl/picorv32.v").is_file() and (root / "rtl/PICORV32-LICENSE").is_file():
        report.ok("the core and its ISC licence travel together", "rtl/picorv32.v, rtl/PICORV32-LICENSE")
    else:
        report.fail("the core and its ISC licence travel together", "rtl/picorv32.v, rtl/PICORV32-LICENSE", "one is absent")

    # Credentials.
    hits: list[str] = []
    scanned = 0
    for path in root.rglob("*"):
        if not path.is_file() or ".git" in path.parts:
            continue
        try:
            content = path.read_text(errors="ignore")
        except OSError:
            continue
        scanned += 1
        for pattern in CREDENTIAL_PATTERNS:
            if pattern.search(content):
                hits.append(str(path.relative_to(root)))
                break
    if hits:
        report.fail("no credential-shaped material in the tree", "the tree", f"{hits[:3]}")
    else:
        report.ok(f"no credential-shaped material in {scanned} file(s)", "the tree")


def main() -> int:
    parser = argparse.ArgumentParser(description="Re-derive the AUD16 release's claims from its own evidence.")
    parser.add_argument("--root", default=".", help="the published tree (default: the current directory)")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    if not root.is_dir():
        print(f"verify: {root} is not a directory", file=sys.stderr)
        return 2

    report = Report()
    check_manifest(root, report)
    check_gates(root, report)
    check_numbers(root, report)
    check_shots(root, report)
    check_exclusions(root, report)

    report.print()
    print()
    if report.failed:
        print(f"verify: {report.failed} check(s) FAILED — the release does not match its own evidence")
        return 1
    print(f"verify: all {len(report.rows)} checks pass — the release matches its own evidence")
    return 0


if __name__ == "__main__":
    sys.exit(main())
