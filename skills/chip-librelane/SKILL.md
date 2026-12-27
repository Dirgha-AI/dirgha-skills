---
name: chip-librelane
description: Use when orchestrating digital RTL-to-GDSII with LibreLane, Yosys, OpenROAD, Magic, KLayout, LVS/PEX/static timing, reproducible flow steps and Ciel PDKs. About 693 GitHub stars checked 26 Dec 2026; maintained FOSSi successor/fork of OpenLane 2. Includes concrete YAML/CLI runs and hard tape-out gates.
license: Apache-2.0
---

# LibreLane RTL-to-GDSII orchestration

## When to use

For a configured digital block/macros on a supported process, using one reproducible flow for lint, synthesis, floorplan/PDN/place/CTS/route, parasitic/timing reports, GDSII, DRC/LVS/extraction/equivalence and violation checks. Use it instead of gluing the twelve projects together ad hoc. It is not an analog-automation system, universal SRAM/IP solution, specification validator, or autonomous fabricator.

## Preconditions

- Supported Python, package/container and Ciel/PDK release chosen together. `librelane 3.0.2` (released 2 Apr 2026; 3.1.1, released 24 Dec 2026, is the current release) was inspected; PyPI, Docker `librelane/librelane`, native dependencies or current Linux/macOS environment must be pinned.
- Project YAML (JSON works too) owns `DESIGN_NAME`, `VERILOG_FILES`, clock/top, top timing signoff files, libraries/macros and PDK details. Resolve `dir::` against project rather than working-directory guess.
- Readable independent RTL verification, SDC and clock/power/IO/reset specs, valid enabled PDK standard-cell library. A successful flow does not independently validate a flawed specification.
- New isolated output/PDK-root directories and resource budget; PDK downloads can be several GiB. Pin image by tag **and digest** instead of `:latest`.

```bash
python3 -m venv .venv && . .venv/bin/activate
python -m pip install 'librelane==3.0.2'
librelane --version
librelane --help
librelane --smoke-test 2>&1 | tee build/librelane-smoke.log
ciel --help
```

The [FOSSi release announcement](https://fossi-foundation.org/blog/2025-08-17-librelane) (dated 17 Jul 2025) explains the OpenLane 2 origin, fork, and 2.4.0 release under the LibreLane name. The [OpenLane README](https://github.com/The-OpenROAD-Project/OpenLane) says OpenLane is in maintenance mode and points new designs to the LibreLane flow. `The-OpenROAD-Project/OpenLane` is a separate repository from the Python `librelane` package and not a synonym for it.

## Commands

### Base YAML and full run

```yaml
# config.yaml — illustrative project-owned starting point, not signoff-certified values.
DESIGN_NAME: top
VERILOG_FILES: dir::src/*.v
CLOCK_PORT: clk
CLOCK_PERIOD: 10.0
PNR_SDC_FILE: dir::constraints/impl.sdc
SIGNOFF_SDC_FILE: dir::constraints/signoff.sdc
FP_CORE_UTIL: 45
PL_TARGET_DENSITY: 0.65
RUN_EQY: true
RUN_CTS: true
RUN_MCSTA: true
RUN_SPEF_EXTRACTION: true
RUN_MAGIC_STREAMOUT: true
RUN_KLAYOUT_STREAMOUT: true
RUN_KLAYOUT_XOR: true
RUN_MAGIC_DRC: true
RUN_KLAYOUT_DRC: true
RUN_LVS: true
```

```bash
mkdir -p build/librelane .pdk
export PDK_ROOT="$PWD/.pdk"
# First inspect compatible hashes; then enable exact supported PDK, outside this recipe.
ciel ls-remote --pdk-family sky130 > build/librelane/pdk-versions.txt
RUN_ID="trial-$(git rev-parse --short=12 HEAD)"
librelane --pdk sky130A --scl sky130_fd_sc_hd --pdk-root "$PDK_ROOT" \
  --flow Classic --design-dir "$PWD" --run-tag "$RUN_ID" \
  config.yaml 2>&1 | tee "build/librelane/${RUN_ID}.log"
```

`sky130_fd_sc_hd` is an actual documented library name, not proof it is the enabled/best library for your design. Validate current PDK manifest, expected voltage/corners and cell evolution; do not assert any `.lib` exists without testing exact path.

### Stage/resume/checks

```bash
# Confirm current installed steps/IDs, do not use old OpenLane-lowercase step names blindly.
python -m librelane.steps --help
librelane --pdk sky130A --manual-pdk --pdk-root "$PDK_ROOT" \
  --flow Classic --design-dir "$PWD" --run-tag "$RUN_ID" \
  -T Yosys.Synthesis config.yaml 2>&1 | tee build/librelane/synth.log

# Dry stage work - resume with matching state and inputs. Do not blend two run IDs.
librelane --pdk sky130A --manual-pdk --pdk-root "$PDK_ROOT" \
  --flow Classic --design-dir "$PWD" --run-tag "$RUN_ID" \
  -F OpenROAD.DetailedRouting config.yaml 2>&1 | tee build/librelane/resume.log

# Inspect logs/state/results rather than trusting terminal progress or exit 0 alone.
find "runs/$RUN_ID" -type f -name resolved.yaml -o -name state_out.json
find "runs/$RUN_ID" -type f \
  \( -iname '*metric*json' -o -iname '*drc*' -o -iname '*lvs*' -o -iname '*timing*' \)
```

Use `--only Magic.DRC`, `--only KLayout.DRC` etc only with explicit matching `initial-state`/run state; otherwise rerunning a just-check step may be on another design. Prefer normal full flow for candidates. `-S/--skip` is never acceptable for required signoff checks in a candidate nomination. Container invocation `--containerized` is available, but requires correct `--container-mount` paths and correct pin/digest. Semantics of configuration keys change with major versions; `--override-config KEY=JSON` output must be recorded.

### Result inventory and candidate hash

```bash
python - <<'PY'
import json, pathlib
p = pathlib.Path('runs') / pathlib.Path(__import__('os').environ['RUN_ID'])
files = sorted(x for x in p.rglob('*.json') if 'metric' in x.name.lower())
for f in files:
    data = json.loads(f.read_text())
    print(f)
    for k, v in data.items():
        if isinstance(v, (int, float)) and any(s in k for s in ('drc__error', 'lvs__error', 'violations')):
            print(' ', k, v)
PY
# Set only after a human/tool has looked up the correct top/final-GDS path in this run.
CANDIDATE_GDS="$PWD/verified-final-layout.gds"
test -s "$CANDIDATE_GDS" && sha256sum "$CANDIDATE_GDS" > build/candidate.sha256
```

Do not infer `design__lvs_error__count` always identically named or that a missing key means zero. Check actual `Checker.LVS`, `Checker.MagicDRC`, `Checker.KLayoutDRC` step results, antenna/timing warnings and manual PDK-check requirements. LibreLane may invoke Netgen and third-party decks under dependencies' own licences.

## Safety rules

- **Hard tape-out wall:** no external upload, signoff representation, fabrication/order/reservation, account acceptance or spend without a separate human authorization bound to exact candidate hash/destination/data/tools.
- Never execute downloaded runsets/Tcl/Python/YAML plugin configurations with host-wide credentials/network access; local code embedding is possible. Archive inputs, cap resources and use dedicated sandbox.
- **No green-by-omission:** no `-S`-skipping signoff, warning filtering to hide DRC/LVS/timing, automated `--overwrite` erasing a failed candidate, or changing SDC until green without independent approval.
- Not production signoff because a terminal reports `success`. SKY130 is experimental; service support may be paused and some manual DRC rules unavailable automatically. Check the current service directly.
- Scans for secrets/private IP/licensed PDK must precede logs/upload. Don't pass auth tokens on `ciel`/flow command line; use no network when a local approved source suffices.
- Check per-tool/PDK/IP licence terms and preserve all notices. No promise that Apache-2.0 orchestration licenses all included dependencies or generated design.
- Bounded formal/equivalence, simulation, static timing and physical checks are separate evidence, not interchangeable certificates.

## Dirgha hook — immutable flow receipt + hard gate

Receipt scope `<design>@<rev>:librelane:<run-id>` stores version/package/image digest, config resolved by flow, step listing + explicit skips/overrides/resume differences, PDK/library/cell hashes, RTL/test/embedded macro provenance, commands/environment allowlist, logs/state/metrics and warnings.

Submission nomination additionally requires complete independent RTL behavior/coverage, multi-corner post-RCX setup/hold, interconnect/connection/power and antenna checks, Magic/KLayout DBs, Netgen LVS, equivalence status/bounds, manually verified unsupported rules, zero unapproved violations, exact top cell/output hash and `UNVERIFIED` list. `clean` without these evidence artifacts is a fail, not ambiguity.

Gate: `chip-design.tapeout` with `tapeout:<design>@<rev>:sha256:<gds>` against `human-review:<id>`, human design/domain reviewer outside tool chain and original-spec review. This draft **does not wire the gate itself**: registry integration and tests are required before using the proposed action. Never self-complete human approval.

**Docs:** [source](https://github.com/librelane/librelane), [design flow](https://librelane.org/), [PyPI v3.0.2](https://pypi.org/project/librelane/3.0.2/), [configuration reference](https://librelane.readthedocs.io/en/latest/reference/step_config_vars.html).
