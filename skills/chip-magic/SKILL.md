---
name: chip-magic
description: Use when Magic VLSI is needed for technology-aware full-custom layout, DRC, device/parasitic extraction, SPICE export and GDSII stream-out. About 745 GitHub-mirror stars checked 26 Dec 2026. Includes headless batch scripts, exact-report requirements and hard tape-out restrictions.
license: Apache-2.0
---

# Magic VLSI layout and extraction

## When to use

Full-custom layout/editing and debugging, PDK-aware DRC, connectivity/device/parasitic extraction, SPICE/CDL output for supported LVS/PEX workflows and streaming supported layout to GDSII. Magic is not RTL simulator/synthesis/P&R, spec validator or the complete LVS comparator/deck by itself.

## Preconditions

- Pinned Magic and matching PDK tech file, startup `.magicrc`, cells/physical IP, valid hierarchy, top cell, port metadata, and supported rule decks. Labeling `met1` etc without correct tech/DRC/extraction rules is meaningless.
- A project-local layout and separate output `.ext`/`.spice`/`.rpt` paths; never overwrite installed reference/PDK cells. File hierarchy dependencies (`addpath`) must be checked.
- LVS comparator such as Netgen must be provided by a compatible enabled flow. Magic output is not automatically an LVS match or foundry signoff.
- Graphics/headless support and Tcl/X11/OpenGL build dependencies resolved. Primary upstream is documented as [opencircuitdesign.com/magic](http://www.opencircuitdesign.com/magic/); GitHub is a maintained mirror. Current `LICENSE` is a BSD-style permissive notice with copyright/disclaimer/export-license wording; no exact SPDX identifier is asserted. Inspect any linked/PDK/library terms separately.

Source build using [current README](https://github.com/RTimothyEdwards/magic#compiling-and-installing):

```bash
git clone https://github.com/RTimothyEdwards/magic.git
cd magic
# Install documented Tcl/Tk/OpenGL/X11 and m4 dependencies for your platform first.
autoreconf -fi
./configure --prefix="$HOME/.local"
make database/database.h 2>&1 | tee build/magic-database.log
make -j "$(nproc)" 2>&1 | tee build/magic-build.log
make install 2>&1 | tee build/magic-install.log
```

For a compiled-tier PDK, Ciel can install enabled tech files. Safari/Finder notes are macOS-specific; do not translate build prerequisites into random Debian version names. Inspect `scripts/config.log` if configuration fails.

## Commands

### Prefer a supported flow for DRC/LVS/stream-out

```bash
# Use exact state/library resolutions and inspect final reports, not only "finished".
librelane --pdk sky130A --manual-pdk --pdk-root "$PDK_ROOT" \
  --flow Classic --design-dir "$PWD" --run-tag REVIEWED_RUN \
  --only Magic.DRC config.yaml 2>&1 | tee build/magic-drc.log
```

Current [LibreLane Magic step](https://github.com/librelane/librelane/blob/main/librelane/steps/magic.py) invokes `magic -dnull -noconsole -rcfile "$MAGICRC"` plus its project Tcl wrapper. Reuse the matching enabled flow's scripts/scripts between intended runs.

### Project-owned extraction script (not a foundry recipe)

```bash
mkdir -p build/magic/extfiles
cat > build/magic/extract.tcl <<'TCL'
# Read-only input; apply TECH-specific settings reviewed against your PDK.
drc off                      # only for an extraction run, never for DRC signoff
locking disable
crashbackups stop
box 0 0 0 0
gds read /absolute/reviewed/input.gds
load top
select top cell
extract path /absolute/project/build/magic/extfiles
extract all
ext2spice lvs
ext2spice -p /absolute/project/build/magic/extfiles
quit -noprompt
TCL
magic -dnull -noconsole -rcfile /absolute/reviewed/top.magicrc \
  build/magic/extract.tcl 2>&1 | tee build/magic/extract.log
```

These commands follow documented Magic batch extraction patterns, but paths, cell choices, models, scale/cap/resistor/comment and ext2spice options are **technology/flow-specific**. Any unknown cell, blank extracted netlist, missing output or error is blocking. `drc off` here trades speed for no checking, so it is forbidden in a DRC receipt.

For DRC/debug, use the exact PDK-supported flow script in headless Tcl, record DRC iteration before completion and extract all violation labels/types from report, for example `Magic.DRC` metadata counts. Do not trust a log ending `quit -noprompt` without evidence of `drc check` actual iteration and top coverage. `drc euclidean on`, `drc style drc(full)` and engine flags must be PDK/version explicit, not generic universal flags.

### Stream-out

```bash
librelane --pdk sky130A --manual-pdk --pdk-root "$PDK_ROOT" \
  --flow Classic --design-dir "$PWD" --run-tag REVIEWED_RUN \
  --only Magic.StreamOut config.yaml 2>&1 | tee build/magic-streamout.log
test -s /absolute/verified/final.gds
sha256sum /absolute/verified/final.gds > build/magic/gds.sha256
```

Prefer *both* Magic and KLayout stream-outs with `KLayout.XOR` for supported SKY130 flows and review residual mismatch/allowlists. A single stream-out file is not an independent geometry check.

## Safety rules

- **Never tape out, pay, submit or publish proprietary layout without explicit human gate on exact hash.**
- Magic Tcl can execute commands/edit cells; untrusted `.magicrc` or `.mag`/script content may include executable code. Inspect and constrain filesystem/network/environment; do not auto-source startup config from downloaded repos.
- Never leave `drc off` in DRC scripts or search only for `DRC complete`. No unreviewed manual `paint`/`erase` replacing failing cells. Fill/antenna/pattern-rule handling requires designated authority.
- Never overwrite shared PDK/reference cell library or copy standard-cell abstract without supporting GDS/model/cells. Distinguish PDK primitive-only cells, unrestricted-owned design and classified/obfuscated layouts.
- LVS proves a relation to the input schematic/netlist only under deck-construction/model assumptions, not functionality. PEX accuracy/validity depends on technology model/options; it neither guarantees SI/EM/reliability nor signoff.
- External GDS/SPICE extraction output may include sensitive IP/net names; maintain licences, attribution and confidentiality.

## Dirgha hook — extraction/DRC/XOR/LVS receipt + hard gate

Receipt scope `<design>@<rev>:magic` records version/build/tech `.magicrc` hashes, exact full command/script/path, input/output GDS/cell/hierarchy, DRC style/options/report/categories, extracted database/netlist/harness hashes, ignored/hidden cells, report parser and errors/failures, `% full` coverage and `UNVERIFIED` items.

Any candidate's LVS report comes from Netgen or approved supported comparator, not fabricated by Magic. Use `chip-design.physical-verify` to collate actual timing, DRC, LVS and manual-rule evidence. Tape-out/submission is hard-gated by `chip-design.tapeout`, `tapeout:<design>@<rev>:sha256:<gds>` against `human-review:<id>` and independent domain/design-owner approval. No self-approval; the proposed registry/gate still requires implementation and testing before use.

**Sources:** [Magic README/build](https://github.com/RTimothyEdwards/magic), [project manual](http://www.opencircuitdesign.com/magic/), [batch flow step](https://github.com/librelane/librelane/blob/main/librelane/steps/magic.py).
