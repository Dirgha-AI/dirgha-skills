---
name: chip-yosys
description: Use when Yosys should handle RTL elaboration, synthesis, gate mapping and synthesis equivalence. About 5.0k GitHub stars checked 26 Dec 2026. Includes lint-adjacent structural checks, generic and Liberty-based synthesis, receipts and no unsupported foundry-signoff claims.
license: Apache-2.0
---

# Yosys RTL synthesis

## When to use

Elaborate synthesizable Verilog/SystemVerilog subsets, optimize RTL, map gates to a supported cell library, inspect inferred cells/memories, prepare a netlist for P&R, or apply supported equivalence/formal passes. Yosys is **not** a simulator replacement, router, DRC/LVS tool, or foundry qualification service. Use `chip-design` for a complete flow.

## Preconditions

- Pinned [Yosys](https://github.com/YosysHQ/yosys) distribution and compatible ABC/dependencies; its easiest documented installation is [OSS CAD Suite](https://github.com/YosysHQ/oss-cad-suite-build/releases), or use your distro package after checking version age.
- Exact source file list, language version, includes/defines, valid top, initialization/reset expectations, supported synthesis constructs. Resolve every blackbox through an approved HDL/IP/cell model.
- For ASIC mapping: the enabled PDK's Liberty/characterization views and explicit memory/support-cell choices. Generic `synth` or FPGA `synth_ice40` is **not an ASIC signoff flow**.
- Project licence inventory: tool is ISC with third-party exceptions; HDL/IP may differ.

Install source after reading [ prerequisites/CMake presets](https://yosyshq.readthedocs.io/projects/yosys/en/latest/getting_started/installation.html):

```bash
git clone --recurse-submodules https://github.com/YosysHQ/yosys.git
cd yosys
# Install the documented C++20, CMake, make and dependency prerequisites first.
cmake --preset release --fresh
cmake --build build-rel --config Release --parallel "$(nproc)"
# Prefer an approved local/staged install; do not use sudo automatically.
yosys -V
```

## Commands

Generic structural check, with a project-owned file list (no testbench unless intended):

```bash
mkdir -p build/synth
yosys -l build/synth/yosys.log -p '
  read_verilog -sv -Iinclude -DMACRO=1 src/top.sv src/module.sv;
  hierarchy -check -top top;
  proc; opt; check -assert; stat;
  write_verilog -noattr build/synth/top.synth.v
'
```

ASIC cell mapping skeleton:

```bash
LIBERTY="$PWD/pdk/RELEASED/lib/verified.lib"
yosys -l build/synth/mapped.log -p "
  read_verilog -sv src/top.sv src/module.sv;
  hierarchy -check -top top; synth -top top;
  dfflibmap -liberty '$LIBERTY';
  abc -liberty '$LIBERTY'; clean; check -assert;
  stat -liberty '$LIBERTY';
  write_verilog -noattr build/synth/top.mapped.v
"
sha256sum build/synth/top.mapped.v src/*.sv > build/synth/inputs.sha256
```

Inspect synthesis with `stat`, `check -assert`, `select -list t:$dff`, `select -list t:$mem`, `select -list t:$dlatch` and critically read warning/unmapped logs. Check `help <command>` for a flag before using it; some commands/parsers require plugin/frontend support.

For an existing reliable reference and after an explicit design/review plan, explore equivalence with `equiv_make`, `equiv_simple`, `equiv_induct`, `equiv_status -assert`, and `sat -verify -prove`; log unproved points. In an orchestrated flow, enable `RUN_EQY: true` and inspect `Yosys.EQY` plus its checker. A bounded proof is a bounded result, not universal function verification.

## Safety rules

- **Tape out requires separate explicit human approval; never submit, spend, or upload because synthesis exited 0.**
- Read Yosys `script` input, TCl/HDL-dependent plugins, untrusted macros and vendor blackboxes before execution; sandbox builds and bound resources.
- Never ignore latch inference, multiple drivers, width truncation, unsupported memory/blackbox, or unmapped cells through log filtering.
- Do not optimize only area/frequency while changing observable reset/protocol behavior. New tests need independent review.
- No hidden PDK/IP or credentials in logs, prompts, external review APIs or output artifacts. Honour license/source notices. `write_verilog` output is not source-IP provenance by itself.
- The example Liberty path is a placeholder. It must be an installed, enabled cell-library timing view, not `sky130_fd_sc_hd.typical.lib` (the released library ships corner-named timing files such as `sky130_fd_sc_hd__tt_025C_1v80.lib`).

## Dirgha hook — receipt + inherited hard gate

Require `chip_receipt` scope `<design>@<rev>:synth`, exact command and tool/library hashes, source manifest, top/defines, log, `stat`, check/warning triage, inferred memory/latch/unmapped/blackbox report, equivalence status and proof bounds. Record `pass`, `fail`, or `bounded`; `UNVERIFIED` items block signoff nomination.

Physical implementation nominates **only the checks, evidence and candidate hash**, never a tape-out decision. `chip-design.tapeout` hard-gates `tapeout:<design>@<rev>:sha256:<gds>` against `human-review:<id>` with a human/domain-expert reviewer and independent evidence; no synthesis result can confer approval.

**Reference:** [Yosys docs](https://yosyshq.readthedocs.io/projects/yosys/en/latest/), [release](https://github.com/YosysHQ/yosys/releases/tag/v0.64).
