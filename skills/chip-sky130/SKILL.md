---
name: chip-sky130
description: Use when provisioning and configuring the SKY130 open PDK using Ciel or documented source builds. About 3.9k GitHub stars checked 26 Dec 2026. Covers sky130A/sky130B, released libraries and experimental-preview/manufacturing limits; never represent a PDK clone as foundry signoff.
license: Apache-2.0
---

# SkyWater SKY130 open PDK

## When to use

When an open digital/analog design explicitly targets supported SKY130 models, libraries and verification collateral, and a compatible flow supports the exact release. It supplies process/device data, primitives, standard cells, documentation and models; it is **not** a synthesizer, router, foundry contract or guaranteed tape-out path.

## Preconditions

- An approved process target, design license/IP review, storage/network budget, isolated install location and pinned compatible PDK/tool/library versions. PDK build can be very large and resource-intensive.
- Read the [upstream warning](https://skywater-pdk.readthedocs.io/en/main/status.html) on every new lock: **experimental preview; not intended for production; replacement by production-ready PDK may interrupt designs; distributed as-is without support/warranty**.
- Choose `sky130A` or `sky130B` deliberately; Ciel `ls-pdks` lists both variants in family `sky130`. Do not claim arbitrary IO, memory or analog primitive support because it appears in docs/model source.
- Use enabled standard-cell-family `.lib`, `.lef`, `.gds`, `.v`/device models and Magic/KLayout/LVS decks from a compatible published build. Standard-cell timing files are corner-named (for example `sky130_fd_sc_hd__tt_025C_1v80.lib`, `…__ss_…`, `…__ff_…`); there is no `sky130_fd_sc_hd.typical.lib`.
- Current shuttle/foundry eligibility, tape-out rules and live service availability **individually confirmed by a human**. No current SKY130 shuttle is promised by this skill.

Recommended packaged install inside project/sandbox:

```bash
python3 -m venv .venv && . .venv/bin/activate
python -m pip install ciel   # then lock the compatible selected version
ciel --version
ciel ls-pdks
mkdir -p .pdk
ciel ls-remote --pdk-family sky130 > sky130-remote-versions.txt
ciel ls --pdk-root "$PWD/.pdk" --pdk-family sky130
# Pick the compatible vendor/tool manifest's hash, not latest or a guessed short hash:
ciel enable --pdk-family sky130 --pdk-root "$PWD/.pdk" PINNED_HASH
ciel output --pdk-family sky130 --pdk-root "$PWD/.pdk"
```

LibreLane 3.0.2 (observed release) includes Ciel; match its `pdk_hashes.yaml` rather than independently choosing an arbitrary PDK. Some examples/libraries are not included by default; inspect `ciel enable -l all` only if intentional and capacity-approved. Ciel defaults to `$HOME/.ciel`; never automatically write there or another user's home.

## Commands

### Use the installed enablement in the supported flow

```bash
# Avoid mixing two different virtual environments or PDK roots.
export PDK_ROOT="$PWD/.pdk"
test -n "$(ciel output --pdk-family sky130 --pdk-root "$PDK_ROOT")"
librelane --pdk sky130A --scl VERIFIED_ENABLED_STD_CELL_LIBRARY \
  --pdk-root "$PDK_ROOT" --flow Classic --design-dir "$PWD" \
  --run-tag REVIEWED_RUN config.yaml 2>&1 | tee build/sky130-flow.log
```

For manually supplied tech files use `--manual-pdk` (visible as `--volare-pdk/--manual-pdk` in current `librelane --help`); inspect every reported path/technology prefix. Never copy files from random tool releases into a global PDK directory.

### Raw-source path (only if building library output yourself)

```bash
# Pinned-source replacement only; do not pretend this clone is a ready toolchain.
git clone https://github.com/google/skywater-pdk.git
cd skywater-pdk
python3 -m pip install --user -r requirements.txt  # prefer an isolated venv instead
make third_party
make -j "$(nproc)" libraries     # potentially very large; official README warns strongly
```

The documented `make timing` rebuilds `--all` new library information. A successful `make` is not physical signoff either. Submodule URLs/globs can change; release tarballs/Ciel reduce resource risk. Inspect `.gitmodules`, source licence headers and per-cell warranties; the top Apache-2.0 licence does not mean every dependency or library artifact has identical terms.

### Verification target for any candidate

```bash
# Prefer the compatible flow's configured steps; no arbitrary downloaded DRC deck.
librelane --pdk sky130A --manual-pdk --pdk-root "$PDK_ROOT" \
  --flow Classic --design-dir "$PWD" --run-tag SAME_REVIEWED_RUN \
  --only Magic.DRC config.yaml 2>&1 | tee build/sky130-magic-drc.log
# Repeat KLayout.DRC, Netgen.LVS etc through the same immutable run state.
find runs/SAME_REVIEWED_RUN -type f \
  \( -iname '*drc*' -o -iname '*lvs*' -o -iname '*metrics*' \) -print
```

Review the DRC `.rpt`/KLayout `.lyrdb` + `.json`, exact stairs/antenna/fill/seal/density switches, every selector/waiver/manual rule, and Netgen LVS detailed mirrors. A matching `No LVS errors` alone without confirmed top cell/result is not enough. Some automated decks cannot verify every rule, per [upstream verification docs](https://skywater-pdk.readthedocs.io/en/main/verification.html).

## Safety rules

- **Never tape out, buy/reserve a shuttle, upload a design or send credentials without explicit human approval.** PDK download is free; fabrication, packaging, IP, engineering, testing and compute are not.
- **Never assert SKY130 output is production-qualified/foundry-ready.** Current open PDK documentation explicitly rejects that blanket claim. GDSII can be fabricated only subject to each service's current acceptance and checks.
- The SKY130 metal stack uses five listed aluminum layers in upstream process-stack documentation; do not automatically describe them as copper. Avoid substituting process materials/corners from another PDK.
- No proprietary/NDA foundry material mixed into public artifacts. Inspect download tools and third-party source repositories; sandbox scripts and lock dependencies.
- `sky130A`/`sky130B` library and voltage-height differ; don't mix corners or standard-cell heights without a supported reconciliation/library enablement.
- Arbitrary SRAM is not built in as a signing service. Memory/primitive requires matching executable model, timing corners, layout/abstract, ports and simulation/LVS/reliability test. Mark missing `UNVERIFIED`.
- Follow manual rules that automated decks do not cover and maintain licenses/notices. No global `PDK_ROOT` change or system-wide installation without approval.

## Dirgha hook — environment + provenance scan + inherited tape-out gate

Require `chip_receipt` scope `sky130:<variant>:<library>:<pdk-hash>`, exact origin/source commit/release manifest, selected variants/libraries, tool integration, file/tool hashes, disk use, executed-source versus prebuilt status, and supported-model inventory. Include and separately sign licences, unbuilt/unsupported cells/macro, current fab/service status and explicit `UNVERIFIED` limits. A hash alone is not qualification.

Physical verification receives an actual report, not a licence badge. Tape-out requires `chip-design.tapeout`, scope `tapeout:<design>@<rev>:sha256:<gds>` against `human-review:<id>` with the named human design owner and original spec; the agent cannot self-approve download/purchase/upload.

**Sources:** [SkyWater README](https://github.com/google/skywater-pdk), [library/process docs](https://skywater-pdk.readthedocs.io/en/main/), [Ciel](https://github.com/fossi-foundation/ciel).
