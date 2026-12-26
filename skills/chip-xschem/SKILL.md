---
name: chip-xschem
description: Use when Xschem should edit hierarchical analog/digital schematics and symbols with Verilog/VHDL/SPICE netlisting and simulator interfaces. About 529 GitHub-mirror stars checked 26 Dec 2026. Covers source install, headless netlisting, model/verification receipts and no automatic analog tape-out claims.
license: Apache-2.0
---

# Xschem schematic capture and netlisting

## When to use

For hierarchical circuit schematics/symbols, reusable parametric analog/mixed-signal and digital designs, and Verilog/VHDL/SPICE netlists that feed separately configured simulators or layout/verification flow. It is not itself a circuit simulator, synthesizable RTL guarantee, router, DRC/LVS checker or analog signoff kit. Netlisting is **not** simulation.

## Preconditions

- Pinned Xschem binary or reviewed source build, Tcl/Tk/X11/Cairo/Bison/Flex and supported project/device libraries; matching PDK symbols, model/corner includes, netlisting backends and an actual simulator (for example a supported SPICE implementation).
- Source/plugin licenses: Xschem GPL-2.0-or-later; symbol libraries, models, generated schematics, included components and PDK collateral are separate.
- Intended netlist format and top, port directions/pin mappings, power domains and model instances, testbench/stimulus/options, simulation vs synthesis intent. `xschem` startup can source system/user config, changing includes/libraries/output.
- Project-local `.sch`/symbol backups and separate generated directories. GUI display for interactive work; `-x` headless Tcl for controlled automation.

Use canonical [install manual](https://xschem.sourceforge.io/stefan/xschem_man/install_xschem.html). The README notes exact GitHub and Codeberg mirrors and other official clones.

```bash
git clone https://github.com/StefanSchippers/xschem.git
cd xschem
./configure --prefix="$HOME/.local"
make -j "$(nproc)"
make install                 # user-owned prefix; no automatic sudo
xschem --version
```

Check `configure` output rather than assuming packages; current docs say packaged versions may lag. Do not remove a working package without explicit permission/backups. Keep a project-owned `--rcfile` when startup state affects reproducibility, but note it also hides user/system definitions that need review.

## Commands

### Headless netlist generation

```bash
mkdir -p build/xschem
xschem -x --no_readline \
  --rcfile "$PWD/reviewed-xschemrc" \
  -o "$PWD/build/xschem" --netlist_path "$PWD/build/xschem" \
  --netlist_filename top.spice \
  -s -n schematics/top.sch -q 2>&1 | tee build/xschem/netlist.log
test -s build/xschem/top.spice

# Verilog netlist: only a netlist backend action, not automatic synthesizable logic correctness.
xschem -x --no_readline -o "$PWD/build/xschem" \
  --netlist_filename top.v -w -n schematics/top.sch -q \
  2>&1 | tee build/xschem/verilog.log
test -s build/xschem/top.v
```

Documented switches: `-n` netlist, `-s` SPICE, `-w` Verilog, `-V` VHDL, `-x` no X/headless command mode, `-o PATH` output, `-q` quit, `--rcfile FILE` specific startup config, `--command TCL`/`--script FILE` Tcl. Use `xschem --help` for installed options; `-s` has context-dependent semantics when used as `-S/--simulate` in GUI paths, so do not silently swap uppercase/lowercase.

### GUI and simulator interface

```bash
# Manual/interactive only; still source-controlled/reviewed.
XSCHEM_USER_LIBRARY="$PWD/library" xschem --rcfile "$PWD/reviewed-xschemrc" schematics/top.sch
# Run GUI Simulate/netlister after checking simulator/model options and exact generated commands.
# Headless simulation only if project explicitly sets simulator and testbench in reviewed xschemrc:
xschem -x --no_readline -s -S schematics/tb_top.sch -q 2>&1 | tee build/xschem/simulate.log
```

`-S/--simulate` triggers the configured simulation backend. It does not prove a simulator exists, model selection correct, or output passed—the tool's transcript plus independent simulation logs and expected measurements are required. If corrections to netlist are needed, fix symbol/schematic pin/stimulus semantics rather than undeclared generated-file editing.

Correlate SPICE/LVS reference netlists with device models, model ports, exact top/subcircuits/power supplies and parameters. Digital Verilog should go through RTL simulation lint and `chip-yosys`; analog blocks need device-level/PVT/Monte Carlo/reliability/ESD etc engineering beyond this set of tools.

## Safety rules

- **No tape-out/price/payment/trust based solely on schematic/netlist/simulation.** Actual candidate physical verification and explicit accountable human approval are mandatory.
- Inspect `.xschemrc`, Tcl commands/scripts and simulator wrappers before sourcing; `--command`, `--script`, `--tcp_port` and Xschem Tcl execute programs/creators. Never open an unauthenticated TCP script interface or allow arbitrary dynamic exec strings.
- Missing model cell library or unresolved schematic is an error; never treat netlist line count/nonempty file as analog correctness.
- No uncontrolled transient/mixed-signal endless simulation. Cap time/resources and treat simulator process return plus written-but-failing `measure` results independently.
- No licensed schematic/model/PDK/netlist upload or logging to unapproved services. `.sch`, symbols, models and simulation waveform/probe data might contain restricted IP.
- No generated artifact licence assumption: check source licence and symbols/PDK/data attribution separately. Pin version/config/backends to avoid simulator-command injection.
- Distinguish specification simulation, post-layout simulation, DRC/LVS and final foundry signoff. Do not describe analog automation as solved by this tool set.

## Dirgha hook — schematic/model receipt + hard-gated submission

Maintain `chip_receipt` scope `<design>@<rev>:xschem` with Xschem/backends/version, schematic/symbol/model/manifest hashes, `xschemrc` behavior/environment, netlist paths/hashes, configured simulator exact argv, model corners/PVT/metrics/failure output, units and domain-expert review. Incomplete models/suppressed warnings or unknown hierarchy block the receipt.

Output `Verilog` is a chip-design input, not tape-out proof; SPICE is a simulation/LVS input depending on deck/settings. The external submission gate is `chip-design.tapeout`, scope `tapeout:<design>@<rev>:sha256:<gds>` bound to `human-review:<id>`, the original specification and independent reviewer, with all physical verification evidence. The agent cannot self-approve.

**Source:** [Xschem README](https://github.com/StefanSchippers/xschem), [manual and CLI](https://xschem.sourceforge.io/stefan/xschem_man/run_xschem.html), [install](https://xschem.sourceforge.io/stefan/xschem_man/install_xschem.html).
