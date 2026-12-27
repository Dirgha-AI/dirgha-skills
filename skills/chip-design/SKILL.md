---
name: chip-design
description: Use when an open-source digital RTL-to-GDSII flow is needed with Yosys, Verilator, Icarus, cocotb, OpenROAD, LibreLane, KLayout, Magic, Xschem and an optional SKY130 PDK. For controller, RISC-V or accelerator prototypes needing synthesis, simulation, physical implementation and layout verification; requires an evidence receipt and human tape-out approval. Never claim autonomous foundry signoff.
license: Apache-2.0
---

# Chip and fab design — digital RTL to GDSII

## When to use

For **digital RTL** projects: HDL generation/language choice (Chisel or Amaranth), RTL simulation/lint, synthesis, supported-memory/IP integration, floorplan, power grid, place/CTS/route, extracted-parasitic timing, DRC/LVS, and candidate GDSII. Xschem captures schematics/netlists; it is not a universal analog-to-layout path.

Prefer `chip-librelane` for an orchestrated supported flow. Use `chip-openroad`, `chip-yosys`, `chip-magic`, or `chip-klayout` directly for a deliberate individual stage or an unsupported integration that you understand. Use `chip-verilator`, `chip-icarus-verilog` and `chip-cocotb` for verification.

**Honest boundary:** GDSII is a layout interchange artifact, not proof of specification correctness, production PDK qualification, or fabricator acceptance. No audited public advanced-node PDK/signoff/IP stack is supplied here. Analog/RF, reliability, high-speed I/O, mixed-signal, ESD/latch-up, full-chip packaging, and specialized memories require appropriate tools, data, and experts. The SKY130 open-source PDK is an **experimental preview, not intended for production** according to its upstream README (26 Dec 2026).

## Preconditions

- A written specification and accountable **human design owner** outside the agent/tool chain.
- A project-local writable workspace and allowed CPU/RAM/disk/time budget; no host-wide installs without permission.
- Pinned tool/container versions, PDK and standard-cell-library release/hash, source commit, supported-cell library, LEF/LIB/GDS/Verilog models, technology and verification decks. Save version output and checksums.
- Supported process/flow combination. A usable PDK integration is not the same as cloning a PDK repository. Check that foundry/fab permits its use and that all libraries/macros/IPs have compatible licences and usage/export permissions.
- Deterministic top module, file list, interfaces, reset/clock semantics, constraints and latency/performance expectations. Include an independent test plan, not just tests generated from the same prose as the RTL.
- Tool verification with `yosys -V`, `verilator --version`, `iverilog -V`, `vvp -V`, `klayout -v`, `magic -dnull -noconsole -rcfile TECH_FILE verified_version.tcl`, `xschem --version`, `librelane --version` as applicable; versions must match the manifest. Never fail open if a version/check command is unavailable.
- The proposed hardware action is `chip-design.tapeout`, scoped as `tapeout:<design>@<rev>:sha256:<gds>`. Bind it to an explicit `human-review:<id>` receipt with the exact artifact, destination, source and verification evidence. **No live Dirgha command, registry or integration was verified here; a SKILL file alone cannot implement a blocking gate.**

## Commands

### 1. Initialize an isolated, pinned environment

```bash
# Create the environment only inside the project or approved sandbox.
python3 -m venv .venv && . .venv/bin/activate
python -m pip install 'librelane==3.0.2'   # pin deliberately, after compatible version review
python -m pip freeze > tools/requirements.lock
librelane --version
ciel --version

# Read the PDK manager's flags; do not trust an old tutorial for a moving CLI.
librelane --help
ciel --help && ciel enable --help
mkdir -p .pdk
ciel ls-remote --pdk-family sky130 > tools/sky130-versions.txt
# Select the version required by the installed librelane/pdk_hashes.yaml or project lock.
# Ciel may download several GiB; request approval before installing outside the sandbox.
ciel enable --pdk-family sky130 --pdk-root "$PWD/.pdk" PINNED_HASH
```

A custom/manual PDK is not approvable merely because `PDK_ROOT` is set. Record the exact path/commit and verify it against the intended library and decks. A container image must use a pinned version and digest; `:latest` is not reproducible.

### 2. RTL and independent verification before physical implementation

```bash
mkdir -p build/{logs,reports}
verilator --lint-only -Wall --top-module top src/*.sv 2>&1 | tee build/logs/verilator-lint.log
iverilog -g2012 -Wall -s tb_top -o build/tb_top.vvp src/*.sv test/tb_top.sv 2>&1 | tee build/logs/iverilog-build.log
vvp build/tb_top.vvp 2>&1 | tee build/logs/rtl-test.log
# Either runner needs a real harness/assertion report; vvp exit 0 alone is insufficient.
python test/run_cocotb.py 2>&1 | tee build/logs/cocotb.log
```

Use the included per-tool skills for runner scripts. Keep test-only files and delays/DPI out of the synthesizable file list unless explicitly supported. Require reported **assertions executed, failures=0, meaningful coverage and seed manifest**; run other supported simulators when event scheduling/semantics matter.

### 3. Synthesis alone, without substituting an FPGA target

```bash
mkdir -p build/synth
LIBERTY="$PWD/.pdk/VERIFIED_PATH/cells/verified-timing.lib"
yosys -p "read_verilog -sv src/*.sv; hierarchy -check -top top; \
  synth -top top; dfflibmap -liberty '$LIBERTY'; \
  abc -liberty '$LIBERTY'; clean; check -assert; \
  stat -liberty '$LIBERTY'; \
  write_verilog -noattr build/synth/top.mapped.v" 2>&1 | tee build/logs/yosys.log
```

This is a skeleton, not a generic SKY130 recipe. The flow may require memory mapping/bit-splitting, custom timing/corner views, supported cell exclusions, buffering, hierarchy flattening choices, SDC, and special power handling. `dfflibmap`/`abc` alone does not make a valid flow. Do not point to `sky130_fd_sc_hd.typical.lib`: the released library ships corner-named timing files (for example `sky130_fd_sc_hd__tt_025C_1v80.lib`), not a `typical.lib`. Use a released, enabled library's actual `.lib`.

### 4. Full flow with a design-owned YAML configuration

```bash
# config.yaml example; values are project-specific, not tape-out defaults.
cat > config.yaml <<'YAML'
DESIGN_NAME: top
VERILOG_FILES: dir::src/*.v
CLOCK_PORT: clk
CLOCK_PERIOD: 10.0
# Keep these separate; the flow's examples use separate PNR and signoff SDC.
PNR_SDC_FILE: dir::constraints/pnr.sdc
SIGNOFF_SDC_FILE: dir::constraints/signoff.sdc
FP_CORE_UTIL: 45      # Starting experiment only; justify floorplan and congestion results.
PL_TARGET_DENSITY: 0.65
RUN_EQY: true
CLOCK_UNCERTAINTY_CONSTRAINT: 0.25
CLOCK_TRANSITION_CONSTRAINT: 0.15
TIME_DERATING_CONSTRAINT: 5
RUN_CTS: true
RUN_MCSTA: true
RUN_SPEF_EXTRACTION: true
RUN_MAGIC_STREAMOUT: true
RUN_KLAYOUT_STREAMOUT: true
RUN_KLAYOUT_XOR: true
RUN_MAGIC_DRC: true
RUN_KLAYOUT_DRC: true
RUN_LVS: true
YAML

RUN_ID="trial-$(git rev-parse --short=12 HEAD)"
librelane --pdk sky130A --scl VERIFIED_LIBRARY --pdk-root "$PWD/.pdk" \
  --flow Classic --design-dir "$PWD" --run-tag "$RUN_ID" \
  config.yaml 2>&1 | tee "build/logs/librelane-${RUN_ID}.log"
```

For a pure synthesis-only pass, add `-T Yosys.Synthesis`. For diagnosis, use the step ID printed by the flow: `-F OpenROAD.DetailedRouting` or `-T Magic.DRC`; a resume must load the same immutable inputs and preceding state. **Never use `-S/--skip` for signoff steps on a submission candidate.** `RUN_EQY=true` is an intent, not proof; read its checker report and unrecognized netlist/cell warnings. Some sequential/functional checks and third-party memory macros require custom handling.

### 5. Verify the actual candidate artifacts

```bash
# Find paths from run state; never glob into a file from a wrong/older run.
find "runs/$RUN_ID" -maxdepth 4 -type f \
  \( -name '*state*json' -o -name '*metrics*json' -o -name '*drc*' -o -name '*lvs*' \)
# Supply the exact final GDS and check a fresh directory, not a stale report.
CANDIDATE_GDS="$PWD/verified/run/final/gds/top.gds"
test -s "$CANDIDATE_GDS"
sha256sum "$CANDIDATE_GDS" config.yaml tools/requirements.lock > build/candidate.sha256
```

Save the resolved flow listing, all logs/state/metrics, source and PDK revisions, SDC/corner views, top cell, LEF/GDS/model versions, final netlist, SPEF, LVS/PEX outputs, DRC report databases, antenna/density/power/connection reports, and visual layout review. Do not reduce these to one `grep pass` or a successful shell exit.

### 6. Human-only submission

```bash
# Inspection only — no network upload or purchase:
sha256sum -c build/candidate.sha256
```

Payment, foundry/shuttle submission, account acceptance, IP transfer, external upload, and sharing proprietary layout need an explicit separate approval bound to this **exact GDS hash**, intended destination, commit, and report set. Re-read shuttle dates/terms and fabrication rules on the intended submission date; services can pause or change process support without changing these tools.

## Safety rules

- **Tape out / spend / upload restrictions:** never submit, pay, reserve, upload outside the approved sandbox, or accept fabrication terms without explicit human approval. Local simulation/synthesis/output generation does not authorize any of these actions.
- **Never expose secrets or licensed collateral:** .ssh contents, tokens, .netrc, credentials, private source, licensed PDK/IP, NDA decks, design specifications and GDS must stay inside their approved scope. Do not include tokens in command lines or receipts.
- **Untrusted source/tool scripts:** HDL reads real files; Yosys `script`, Xschem Tcl, Magic Tcl, KLayout scripts and buildfile defines may execute code. Read before executing, sandbox, use allowlisted argument arrays, bound resources, and inspect dependency downloads.
- **No green-by-deletion:** never hide warnings, waive DRC/LVS or timing violations, disable checkers, update goldens, weaken tests or remove independent properties without documented owner review. Never optimize toward benchmark scores at the expense of the interface/spec.
- **Licence and output provenance:** check tool, HDL/IP, PDK/per-file library, fonts/math libraries, and third-party media terms separately. Preserve notices; do not claim all generated files have the same licence as their tool.
- **Integrity:** pin every input and preserve logs; distinguish verified report, bounded proof, manual review, and `UNVERIFIED`. Verify DRC/LVS with compatible decks/rules on the exact candidate. Check manual DRC rules the decks cannot verify.
- **No broad marketing claims:** do not call output foundry-ready, signoff-complete, free silicon, automatically correct, or equivalent to an advanced-node production flow. Specifying `sky130A` is not selecting a manufacturing slot.

## Honest limits

- Timing checks evaluate supplied constraints, corners and models; they cannot infer omitted clock/reset/I/O behavior or prove transistor/analog behavior, signal integrity or reliability.
- Formal proof is only as good as its properties/assumptions. Bounded proof and equivalence do not establish design intent.
- Memory macros need matching behavior, timing/corners, abstracts, layout, and placement/test strategy. Do not infer enormous registers as a substitute or assume any arbitrary generator is supported.
- Analog/RF/mixed-signal design needs appropriate simulators/models, device-level review, matched connectivity/parasitic models, reliability/ESD/packaging work and human domain experts. Schematic entry or static-cell synthesis does not supply these automatically.
- Each fabricator/service owns acceptance, current process availability, IP/geometry constraints, final mask operations, price and delivery. None is promised by this skill.

## Dirgha hook — receipts + hard tape-out gate — **MANDATORY**

This proposed hardware gate follows the example skill's principle that numeric/process results come from evidence, not an agent's assertion. The agent never self-approves a tape-out. A named human design owner reviews against the original specification and independent checks. Missing, mismatched, revoked or expired review evidence blocks submission. `clean` alone is not enough.

**Action registry:** register `chip-design.rtl`, `.synth`, `.pnr`, `.physical-verify`, `.tapeout`. The last is hard-gated. Specific name is a proposed registry binding; do not assume it exists until registrar/verifier integration lands.

**Per-run receipt:**

```text
gate: chip_receipt
design: <design>@<immutable-rev>
action: <define|rtl-test|synth|pnr|physical-verify|tapeout>
toolchain: <tool/container versions + checksums>
pdk: <family, variant, PDK/library commit, enabled cell models, tech/deck hashes>
inputs: <spec and sources plus licences, constraints, macros/IP, seeds>
evidence: <lint, assertion/coverage, formal status/bounds, synthesis audit, multi-corner timing,
           DRC DB, extraction/LVS/PEX report, disconnected-pin/antenna/power results, visual review>
candidate_gds_sha256: <64 hex>       # physical-verify/tapeout only
unverified: <all manual/not-run/not-supported items>
reviewer: <named independent human>
verdict: pass | fail | bounded
commands: <exact commands/args + working directory>
time: <RFC3339>
```

**Tape-out hard gate (proposed contract):** action `chip-design.tapeout`; scope `tapeout:<design>@<rev>:sha256:<gds>`; linked `human-review:<id>`, named accountable approver, destination, review time and expiry/revocation policy. Review the exact layout, original specification and independent implementation/physical evidence. An agent cannot manufacture its own approval. This is a design for a future registry/binding, not a verified command or current capability.

### Evidence order

Reviews must cover the original specification, independently derived tests/oracles, functional results, synthesis/final-netlist equivalence where supported, constraints/corners, and exact candidate physical checks. If an automated evaluation classifier is later trained to assist review, that separate task should adopt the repository's `eval-gate` skill and its measured same-split baselines; no classifier metrics or integration are claimed here.
