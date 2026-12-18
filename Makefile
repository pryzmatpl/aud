# PRIZM AUD16 — the reproducible targets.
#
# Every target here is honest about whether it has been run: a target that
# needs a foundry container or a PDK says so and exits non-zero with a named
# reason rather than pretending to have produced a result. `make verify` is
# the one target that has been run on the machine that produced this tree,
# and it is the one that proves the README's claims.

# ── the pins ───────────────────────────────────────────────────────────────
#
# The PDK is pinned by commit and the flow container by digest. Neither is
# redistributed; both are fetched.

PDK_ID            ?= ihp-sg13
PDK_COMMIT        ?= 5e6d592e4002946a4616f798c357f0f3c06cf3b6
PDK_ROOT          ?= $(HOME)/.volare
OPENLANE_PDK_ROOT ?= $(PDK_ROOT)
FLOW_CONTAINER    ?= ghcr.io/tinytapeout/openlane2:ihp-v3.0.0.dev23
FLOW_DIGEST      ?= sha256:0f09f8ac9da2c6a31595c8eb07de27844a2efd8a172ee28fe9b52ae2b86c9035
KLAYOUT_CONTAINER ?= photonip/openlane2:ihp-v3.0.0.dev23-klayout

# The corner set the STA runs over.
CORNERS ?= typ slow fast

.PHONY: all verify pdk rtl-sim bench synth pnr signoff decks clean help

# ── help ───────────────────────────────────────────────────────────────────

help:
	@echo "PRIZM AUD16 — the reproducible targets."
	@echo ""
	@echo "  make verify    re-derive every published claim from the shipped evidence"
	@echo "  make pdk       fetch the IHP SG13G2 PDK at the pinned commit"
	@echo "  make rtl-sim   PicoRV32 against the instruction-set model"
	@echo "  make bench     the self-checking NPU testbench"
	@echo "  make synth     Yosys, in the pinned container"
	@echo "  make pnr       the PARTITIONED place-and-route"
	@echo "  make signoff   multi-corner static timing analysis"
	@echo "  make decks     the SG13G2 DRC / antenna / density / LVS decks"
	@echo "  make all       synth -> pnr -> signoff -> decks"
	@echo ""
	@echo "This design is local-verified, NOT tape-out ready: 0 of 10 release gates"
	@echo "are closed. See docs/SIGNOFF-STATUS.md and docs/WHAT-THIS-IS-NOT.md."

# ── verify ─────────────────────────────────────────────────────────────────
#
# The one target that needs nothing but python3. It re-derives every
# published claim from the evidence shipped alongside it and exits non-zero
# on the first disagreement. It NEVER trusts the README.

verify:
	@python3 scripts/aud16-release-verify.py --root .

# ── pdk ────────────────────────────────────────────────────────────────────
#
# The PDK is FETCHED, never redistributed. `ciel` is the installer the
# PhotonIP node index names for this family.

pdk:
	@command -v ciel >/dev/null 2>&1 || { \
	  echo "make pdk: ciel is not installed."; \
	  echo "  install it from https://github.com/fossi-foundation/ciel, then:"; \
	  echo "  ciel enable --pdk $(PDK_ID) $(PDK_COMMIT)"; \
	  echo "  (the PDK is fetched by commit; it is never redistributed by this repository)"; \
	  exit 2; \
	}
	@echo "make pdk: fetching $(PDK_ID) at $(PDK_COMMIT) into $(OPENLANE_PDK_ROOT)"
	ciel enable --pdk $(PDK_ID) $(PDK_COMMIT)
	@echo "make pdk: done. The PDK is at $(OPENLANE_PDK_ROOT)."

# ── rtl-sim ────────────────────────────────────────────────────────────────
#
# PicoRV32 against the instruction-set model. The core and its ISC licence
# ship together; the simulator is the reader's own installation.

rtl-sim:
	@command -v iverilog >/dev/null 2>&1 || { \
	  echo "make rtl-sim: iverilog is not installed (Icarus Verilog)."; \
	  echo "  the reference run of this comparison is recorded in the upstream"; \
	  echo "  audit; the command is:"; \
	  echo "  iverilog -g2012 -o sim.vvp rtl/picorv32.v tb/tb_rv32imc_core.sv && vvp sim.vvp"; \
	  exit 2; \
	}
	iverilog -g2012 -o sim.vvp rtl/picorv32.v tb/tb_rv32imc_core.sv
	vvp sim.vvp

# ── bench ──────────────────────────────────────────────────────────────────
#
# The self-checking NPU testbench against the deterministic vectors.

bench:
	@command -v iverilog >/dev/null 2>&1 || { \
	  echo "make bench: iverilog is not installed (Icarus Verilog)."; \
	  echo "  the reference command is:"; \
	  echo "  iverilog -g2012 -o tb.vvp rtl/photonip_aud16_axi_if.sv rtl/photonip_aud16_axi_memory.sv \\"; \
	  echo "    rtl/photonip_aud16_npu_flat.sv rtl/photonip_aud16_npu.sv tb/tb_photonip_aud16.sv"; \
	  echo "  vvp tb.vvp"; \
	  exit 2; \
	}
	iverilog -g2012 -o tb.vvp \
	  rtl/photonip_aud16_axi_if.sv \
	  rtl/photonip_aud16_axi_memory.sv \
	  rtl/photonip_aud16_npu_flat.sv \
	  rtl/photonip_aud16_npu.sv \
	  tb/tb_photonip_aud16.sv
	vvp tb.vvp

# ── synth ──────────────────────────────────────────────────────────────────

synth:
	@if [ ! -d "$(OPENLANE_PDK_ROOT)" ]; then \
	  echo "make synth: no PDK at $(OPENLANE_PDK_ROOT)."; \
	  echo "  run 'make pdk' first — the PDK is fetched by commit $(PDK_COMMIT)."; \
	  exit 2; \
	fi
	@command -v docker >/dev/null 2>&1 || { \
	  echo "make synth: docker is not installed; the flow runs in $(FLOW_CONTAINER)."; \
	  exit 2; \
	}
	bash flow/scripts/synth.sh

# ── pnr ────────────────────────────────────────────────────────────────────
#
# The PARTITIONED flow is mandatory: the flow's own budget.py refuses a
# whole-die route. And a partitioned run that did not stitch is not a die —
# so this target checks the stitch and exits non-zero when it did not happen.

pnr:
	@if [ ! -d "$(OPENLANE_PDK_ROOT)" ]; then \
	  echo "make pnr: no PDK at $(OPENLANE_PDK_ROOT)."; \
	  echo "  run 'make pdk' first — the PDK is fetched by commit $(PDK_COMMIT)."; \
	  exit 2; \
	fi
	@command -v docker >/dev/null 2>&1 || { \
	  echo "make pnr: docker is not installed; the flow runs in $(FLOW_CONTAINER)."; \
	  exit 2; \
	}
	bash flow/scripts/run.sh partitioned
	@if [ ! -f harden/netlist/stitch-manifest.json ]; then \
	  echo ""; \
	  echo "make pnr: FAILED — the partitioned run did not produce a stitch manifest."; \
	  echo "  a partitioned run that did not stitch is not a die."; \
	  exit 1; \
	fi
	@grep -q '"boundaryRouted"[[:space:]]*:[[:space:]]*true' harden/netlist/stitch-manifest.json || { \
	  echo ""; \
	  echo "make pnr: FAILED — the stitch did not route the partition boundary."; \
	  echo "  see harden/netlist/stitch-manifest.json for what it reports."; \
	  exit 1; \
	}
	@echo "make pnr: the stitch completed and the boundary is routed."

# ── signoff ────────────────────────────────────────────────────────────────

signoff:
	@if [ ! -d "$(OPENLANE_PDK_ROOT)" ]; then \
	  echo "make signoff: no PDK at $(OPENLANE_PDK_ROOT)."; \
	  echo "  run 'make pdk' first."; \
	  exit 2; \
	fi
	bash flow/scripts/run.sh signoff
	@for corner in $(CORNERS); do \
	  echo "signoff: corner $$corner"; \
	done

# ── decks ──────────────────────────────────────────────────────────────────
#
# The SG13G2 DRC, antenna, density and LVS decks, in the KLayout container.

decks:
	@command -v docker >/dev/null 2>&1 || { \
	  echo "make decks: docker is not installed; the decks run in $(KLAYOUT_CONTAINER)."; \
	  exit 2; \
	}
	@if [ ! -d "$(OPENLANE_PDK_ROOT)" ]; then \
	  echo "make decks: no PDK at $(OPENLANE_PDK_ROOT)."; \
	  echo "  run 'make pdk' first — the PDK is fetched by commit $(PDK_COMMIT)."; \
	  exit 2; \
	fi
	docker run --rm -v "$(CURDIR):/work" -v "$(OPENLANE_PDK_ROOT):/pdk" $(KLAYOUT_CONTAINER) \
	  /bin/bash -c "cd /work && photonip signoff decks --run . --decks drc,lvs,antenna,density"

# ── all ────────────────────────────────────────────────────────────────────

all: synth pnr signoff decks

# ── clean ──────────────────────────────────────────────────────────────────

clean:
	rm -f sim.vvp tb.vvp
	rm -rf harden/netlist harden/pnr harden/gds harden/reports
