---
name: chip-klayout
description: Use when KLayout should inspect/edit GDSII/OASIS, run PDK-aware batch DRC or perform XOR comparison. About 1.3k GitHub stars checked 26 Dec 2026; active, unarchived repository. Includes verified CLI conventions, parsing actual violation databases and independent physical-signoff gates.
license: Apache-2.0
---

# KLayout layout inspection, DRC and XOR

## When to use

Inspect/edit GDSII/OASIS and layer databases; visualize polygons/connectivity and screenshots; run PDK-supported DRC scripts in batch or GUI; perform polygon/layout comparison (for example independently streamed GDS outputs). KLayout alone is not RTL synthesis, place-and-route, SKY130's complete standalone LVS flow or functional verification.

## Preconditions

- Pinned version, licensed/current PDK tech package and **compatible DRC runset**. Do not use generic rules from another technology or a blog boilerplate.
- Correct layout/top-cell/library paths and all referenced cells; fully resolved macros, fill/seal/pad/voltage requirements. HEADLESS display setup where appropriate.
- Read runset switches and `-rd` variables. The LibreLane `sky130A` integration uses names such as `feol`, `beol`, `floating_metal`, `offgrid`, `seal`, `thr`, `threads`; generic decks may need entirely different definitions.
- Use the exact named [GitHub repository](https://github.com/KLayout/klayout) and official [build page](https://www.klayout.de/build.html). Its unarchived repository received updates during this snapshot; no Codeberg canonical-home claim was verified. The current `COPYRIGHT` grants **GPL-3.0-or-later**; separate library/plugin/build dependencies/output licences must be checked.

The [source build](https://github.com/KLayout/klayout#building) uses `./build.sh` with Qt/qmake and optional Ruby/Python bindings. Obtainable binaries or distro packages may be easier, but version/deck compatibility still needs validation.

```bash
# Approved prerequisite installation and source directory first.
git clone https://github.com/KLayout/klayout.git
cd klayout
./build.sh -j "$(nproc)" 2>&1 | tee build-klayout.log
./build-release/klayout -v  # README-documented output path
klayout -v                 # or invoke a separately packaged installed binary
```

Check platform-specific instructions for macOS/Windows rather than assuming the Linux path. Save the selected binary version and build prerequisites with any runset evidence.

## Commands

### Prefer flow-configured DRC

```bash
# Exact installed/resolved inputs and state are critical for targeted rechecks.
librelane --pdk sky130A --manual-pdk --pdk-root "$PDK_ROOT" \
  --flow Classic --design-dir "$PWD" --run-tag REVIEWED_RUN \
  --only KLayout.DRC config.yaml 2>&1 | tee build/klayout-drc.log
```

### Direct DRC batch

```bash
# Values are resolved from YOUR installed PDK, never assumed from an internet path.
RUNSET=/absolute/reviewed/pdk/path/sky130A_mr.drc
GDS="$PWD/verified/top.gds"
TOPCELL=top
OUT="$PWD/build/klayout"
mkdir -p "$OUT"
klayout -b -zz -r "$RUNSET" \
  -rd input="$GDS" -rd topcell="$TOPCELL" \
  -rd report="$OUT/drc.lyrdb" -rd feol=true -rd beol=true \
  -rd floating_metal=true -rd offgrid=true -rd seal=false \
  -rd thr=4 -rd threads=4 2>&1 | tee "$OUT/drc.log"
test -s "$OUT/drc.lyrdb"
```

This matches the **actual LibreLane sky130 DRC subprocess shape** checked 26 Dec 2026. Every runset option still requires human/flow interpretation (e.g. seal treatment is not universal). `-zz` puts KLayout in non-GUI/nonmodal batch mode. Direct script `-r` or embedded KLayout DRC Dsl is arbitrary executable code; inspect it and set restricted flags only according to version security model.

Convert XML/violations using the PDK/flow-supplied converter (LibreLane `xml_drc_report_to_json.py`) and retain both formats. Parse counts by category/severity, bbox, top cell, full database/provenance; do not rely only on `grep` or file existence.

### GUI visual inspection and independent stream-out comparison

```bash
# Interactive inspection — not headless automation or permission to publish screenshots.
klayout "$GDS"

# Prefer flow's known compatible XOR script/options:
librelane --pdk sky130A --manual-pdk --pdk-root "$PDK_ROOT" \
  --flow Classic --design-dir "$PWD" --run-tag REVIEWED_RUN \
  --only KLayout.XOR config.yaml 2>&1 | tee build/klayout-xor.log
```

For direct XOR, use a reviewed `-r script.rb` with `-rd a=... -rd b=... -rd output=...` and known layer mapping/tolerance/top handling. Merely launching `kdiff`, `klayout -e a.gds b.gds`, or comparing file hashes is not a geometric equivalence proof. Registry-variable names are script-defined, not standard global KLayout options.

## Safety rules

- **Never tape out, spend, submit or disclose GDS solely after DRC/XOR/GUI review.** Require independent domain expert, all flow receipts and exact candidate gate.
- Never use KLayout GUI edits or `-rd` overrides to hide type/severity counts, floating-metal/offgrid or missing manual rules. Waivers require identity/reason/authority/expiry.
- Untrusted `.lym`/Ruby/Python/DRC macros can execute filesystem/system code. Run in least-privilege sandbox, read before execution, and don't auto-load unknown plugins/macros.
- No auto-commit of edits into foundry libraries/PDK; never alter fatal-rule decks. Copy design into project workspace, use overlay/read-only PDK, and snapshot before edit.
- DRC clean only means selected rules run under selected options, not intent/LVS/complete coverage. Recheck exact candidate after any fill/seal, flattening or manipulation.
- Respect copyright/NDA and screenshots/locations; no unapproved uploads of layout, unlicensed PDK or data. KLayout source licence doesn't grant arbitrary third-party layout or PDK rights.
- No `deep`/hierarchical/tile option assumptions across unsupported versions; preserve actual command, file path, top and hash.

## Dirgha hook — violation-database scan + hard tape-out gate

Receipt scope `<design>@<rev>:klayout-drc` or `:xor`: exact layout/top-cell/hash, tool/runset/library build hashes, full `-rd` options/rules, `.lyrdb`/JSON/log/semantic step report, category/severity/waivers and expert visual review. Missing runset (step skipped), empty/unreadable report, process abort or unresolved top blocks pass.

Any external fabrication candidate additionally requires `chip-design.physical-verify` evidence, a named reviewer and the hard `chip-design.tapeout` gate, scoped to `tapeout:<design>@<rev>:sha256:<gds>` and bound to `human-review:<id>`. This stage can never waive its own violation. Human design-owner review is required; this draft does not itself implement the gate.

**Source:** [KLayout README/build](https://github.com/KLayout/klayout#building), [LibreLane KLayout implementation](https://github.com/librelane/librelane/blob/main/librelane/steps/klayout.py).
