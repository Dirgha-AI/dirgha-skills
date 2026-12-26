---
name: chip-openroad
description: Use when OpenROAD is needed for digital floorplan, power grid, placement, clock-tree synthesis and multilayer routing, with Tcl/ODB interfaces and timing/parasitic-signoff integration. About 3.4k GitHub stars checked 26 Dec 2026. Covers current Bazel install, headless flow runs, evidence receipts and physical-signoff boundaries.
license: Apache-2.0
---

# OpenROAD physical implementation

## When to use

For digital block physical implementation: floorplanning, tap/endcap, power distribution, global/detail placement, CTS, global/detail routing, antenna/fill handling, parasitic extraction and timing views via OpenROAD's tools. Use `chip-librelane` unless there is a specific project-supported OpenROAD-flow/scripts recipe. OpenROAD alone does not capture RTL specs, verify logic function or guarantee manufacturing signoff.

## Preconditions

- Pinned binary or compatible supported source dependencies, technology LEF, Liberty corners/cell views, supported hierarchies/macros/pad cells, SDC and floorplan/pad/pin/PDN constraints.
- Synthesis gate netlist with deliberate memory mapping and no unapproved blackboxes. Full library/model provenance, PDK licence/permission and written constraints check.
- Compute/headless environment controlled for runtime/memory/disk. Pin Qt GUI/runtime compatibility even for some command-line use.
- Decide whether the supported project's flow vs duplicate hand-written flow is authoritative. Pin release and verify checksums; all tools retain run/database/version evidence.

Install using current [build guide](https://github.com/The-OpenROAD-Project/OpenROAD/blob/master/docs/user/Build.md). **CMake is no longer supported (removed 1 Nov 2026); use Bazel.**

```bash
git clone --recursive https://github.com/The-OpenROAD-Project/OpenROAD.git
cd OpenROAD
sudo ./etc/DependencyInstaller.sh         # build prereqs need explicit host permission
bazelisk run --//:platform=cli //:install
openroad -version
```

Prefer a [prebuilt release](https://github.com/The-OpenROAD-Project/OpenROAD/releases), verifying `SHA256SUMS`; container deployment is documented in the build guide. A portable `.tar.gz` can go under `$HOME/.local` without `sudo`. Do not pipe unknown release archives to a root shell.

## Commands

```bash
openroad -help
openroad -help meta
openroad -exit -no_init flow.tcl 2>&1 | tee build/openroad/timing.log
```

`flow.tcl` should load reviewed technology/library inputs, read exact synthesized netlist/DEF, attach SDC, perform an explicitly ordered flow, and emit reports/database/layout:

```tcl
# Illustrative commands; project supplies reviewed env/Tcl variables and technology integration.
read_lef $::env(TECH_LEF)
read_lef $::env(CELL_LEF)
read_liberty $::env(TIMING_LIB)
read_verilog $::env(NETLIST)
link_design top
read_sdc $::env(SDC_FILE)
report_checks -format full_clock_expanded -fields {slew cap input_pins nets fanout} -digits 4
report_wns
report_tns
write_db build/openroad/post.odb
write_verilog build/openroad/final.v
```

The commands above are a load/report skeleton, not a ready-to-route generic recipe. Environment/Tcl variable names are project-specific; OpenROAD's most complete supported recipes use versioned Makefile **and** Tcl infrastructure. Do not `source` a Makefile `config.mk` into Tcl. Start with [flow tutorials](https://openroad-flow-scripts.readthedocs.io/en/latest/tutorials/FlowTutorial.html) and correct OpenROAD-flow-scripts version, not third-party 2023 scripts.

For project regression only:

```bash
# From OpenROAD source with approved pre-requisites/toolchain:
bazelisk test //test:flow_tests 2>&1 | tee build/openroad/regressions.log
```

For actual design convergence inspect: WNS/TNS each used/corner with units, max slew/cap/fanout, clock latency/skew, setup/hold both pre/post-CTS and post-route extraction, utilization/congestion, power-grid/unconnected pins, antenna, detailed-route violations and reproducible `.odb` state. Zero DRC in a router alone is not full-Pdk DRC; post-route flow must run Magic/KLayout/LVS/etc.

## Safety rules

- **Never tape out/upload/spend autonomously after routing or timing closure.** Exact GDS and the required signoff reports need independent review and a named design owner.
- Any `source`, `eval`, plugin/ODB binding or repository script from untrusted source executes code; don't use an `eval` path generated from an unknown repository. Limit filesystem/environment, network and resource exposure.
- Never conceal route/timing/antenna violations, allow unused false paths to mask clocks, or replace failing SDC with a relaxed target without independent design-owner change review.
- Don't mutate live library tech files, delete logs, or link old `.odb` against new libraries. Hash and pin every input and use immutable candidate artifacts.
- Keep licensed PDK, macro, pinout and private network topology out of public logs/APIs. Check PDK/IP/cell/database and OpenROAD-project BSD-3-Clause terms separately.
- OpenSTA timing under OpenROAD cannot establish omitted clocks/corners/analog behavior or prove complete signal integrity/variation/reliability signoff; label bounded coverage and missing manual checks.
- Five or more metal layers are process-specific, not universally copper; use the PDK's actual stack and layer names.

## Dirgha hook — physical-run receipt + candidate-only gate

Emit `chip_receipt` scope `<design>@<rev>:openroad:<stage>` listing release/checksum, Tcl/script commit, PDK/lib/lefs/SDC/netlist hashes, commands/stage IDs, resource/time envelope, final database hash, clock/corner tables, WNS/TNS/units, congestion/placement/route/antenna/PDN/power warnings, waiver reasons and independent reviewer.

Require exact-stage completed; no skipped physical or signoff steps for a submission nomination. `chip-design.tapeout` is always a hard gate `tapeout:<design>@<rev>:sha256:<gds>` against `human-review:<id>`. GDS output only nominates this review; it does not pass it. No signing integration is assumed to exist.

**Docs:** [OpenROAD](https://openroad.readthedocs.io/en/latest/), [flow-scripts tutorial](https://openroad-flow-scripts.readthedocs.io/en/latest/tutorials/FlowTutorial.html).
