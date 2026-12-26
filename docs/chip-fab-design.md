# Chip and fab design index

The Chip and fab design category covers the open-source digital RTL-to-GDSII toolchain and the SKY130 open PDK. Each skill is one folder under `skills/chip-<tool>/SKILL.md`, follows the same Agent Skills front matter as the rest of the repository, and gives an agent the concrete commands, preconditions, safety rules and evidence receipt for one stage. These are local execution tools, not remote SaaS scanners; their primary artifacts are reproducible tool logs, reports and hashes.

These skills are proposed instructions, not claims of tape-out-tested integration. No chip was synthesized, routed, DRC/LVS-checked, submitted or fabricated as part of this package. Exact tool commands remain subject to installed-version verification before use.

## Categories

| Category | Skills | What the agent gets |
|---|---|---|
| Chip and fab design | `chip-design`, `chip-yosys`, `chip-chisel`, `chip-amaranth`, `chip-verilator`, `chip-icarus-verilog`, `chip-cocotb`, `chip-sky130`, `chip-openroad`, `chip-librelane`, `chip-klayout`, `chip-magic`, `chip-xschem` | Pinned tool and PDK provenance, RTL generation and lint, simulation and verification, synthesis, physical implementation, DRC/LVS/extraction, and a human-approved tape-out gate |

## Skills

| Skill | Category | Tool | What it covers | Dirgha hook |
|---|---|---|---|---|
| [`chip-design`](../skills/chip-design/SKILL.md) | Chip and fab design | Umbrella flow | RTL generation, simulation and lint, synthesis, floorplan/place/CTS/route, parasitic and timing reports, DRC/LVS/extraction, candidate GDSII | Receipt + hard tape-out gate |
| [`chip-yosys`](../skills/chip-yosys/SKILL.md) | Chip and fab design | [Yosys](https://github.com/YosysHQ/yosys) | RTL elaboration, synthesis, gate mapping and synthesis equivalence | Receipt + inherited hard gate |
| [`chip-chisel`](../skills/chip-chisel/SKILL.md) | Chip and fab design | [Chisel](https://github.com/chipsalliance/chisel) | Typed Scala hardware generators and emitted SystemVerilog | Receipt + hard-gated tape-out |
| [`chip-amaranth`](../skills/chip-amaranth/SKILL.md) | Chip and fab design | [Amaranth](https://github.com/amaranth-lang/amaranth) | Synthesizable Python HDL and Verilog generation | Receipt + hard gate |
| [`chip-verilator`](../skills/chip-verilator/SKILL.md) | Chip and fab design | [Verilator](https://github.com/verilator/verilator) | Compiled simulation, C++/SystemC harness, assertions, coverage and lint | Verification receipt |
| [`chip-icarus-verilog`](../skills/chip-icarus-verilog/SKILL.md) | Chip and fab design | [Icarus Verilog](https://github.com/steveicarus/iverilog) | Event-driven Verilog compilation and execution with `iverilog`/`vvp` | Verification receipt |
| [`chip-cocotb`](../skills/chip-cocotb/SKILL.md) | Chip and fab design | [cocotb](https://github.com/cocotb/cocotb) | Python coroutine, reference-model and randomized verification over a supported simulator | Verification receipt + mandatory tape-out wall |
| [`chip-sky130`](../skills/chip-sky130/SKILL.md) | Chip and fab design | [SKY130](https://github.com/google/skywater-pdk) | SKY130 PDK, library, model and rule provisioning and provenance | Environment + provenance scan + inherited tape-out gate |
| [`chip-openroad`](../skills/chip-openroad/SKILL.md) | Chip and fab design | [OpenROAD](https://github.com/The-OpenROAD-Project/OpenROAD) | Floorplan, power grid, placement, CTS, route, RCX and STA interfaces | Physical-run receipt + candidate-only gate |
| [`chip-librelane`](../skills/chip-librelane/SKILL.md) | Chip and fab design | [LibreLane](https://github.com/librelane/librelane) | Reproducible digital RTL-to-GDSII orchestration | Immutable flow receipt + hard gate |
| [`chip-klayout`](../skills/chip-klayout/SKILL.md) | Chip and fab design | [KLayout](https://github.com/KLayout/klayout) | GDSII/OASIS viewing, editing, technology-aware batch DRC and XOR | Violation-database scan + hard tape-out gate |
| [`chip-magic`](../skills/chip-magic/SKILL.md) | Chip and fab design | [Magic](https://github.com/RTimothyEdwards/magic) | Full-custom layout, technology DRC, device/PEX extraction and GDS/SPICE output | Extraction/DRC/XOR/LVS receipt + hard gate |
| [`chip-xschem`](../skills/chip-xschem/SKILL.md) | Chip and fab design | [Xschem](https://github.com/StefanSchippers/xschem) | Hierarchical schematic/symbol editing and Verilog/VHDL/SPICE netlisting | Schematic/model receipt + hard-gated submission |

## Safety and tape-out gate

- Every simulation, synthesis or physical operation emits a `chip_receipt` with design revision, action, tool version, input and PDK hashes, exact commands, evidence, explicit unverified items and, where applicable, the candidate GDS SHA-256.
- Tape-out, external layout upload, account or terms acceptance, reservation and payment are hard human-gated. The proposed gate is `chip-design.tapeout`, scoped as `tapeout:<design>@<rev>:sha256:<gds>` and linked to an explicit `human-review:<id>` by a named human design owner who reviews the original specification and independently derived evidence. Fabrication spending needs separately re-confirmed human consent.
- GDSII output is not specification correctness, complete signoff, foundry acceptance or promised shuttle availability. Upstream SKY130 labels the open PDK an experimental preview not intended for production; some design rules cannot be checked by the automated decks. Analog/advanced-node coverage and current shuttle availability must be separately verified.
- A SKILL file alone does not implement a registry or enforcement wall. Live gate enforcement, if required, is a separate integration with tests before any tape-out action; an agent never self-approves a tape-out.

## Install one skill

```bash
npx skills add Dirgha-AI/dirgha-skills --skill chip-design -a <host>
```

Or copy the folder by hand:

```bash
git clone https://github.com/Dirgha-AI/dirgha-skills.git
cp -r dirgha-skills/skills/chip-design ~/.config/<host>/skills/
```

## What every chip skill contains

- **When to use** - the tasks the skill covers and the tasks it leaves to a human owner.
- **Preconditions** - the pinned tools, PDK and libraries, the written specification and the human design owner.
- **Commands** - the concrete CLI, Tcl and Python commands for one stage.
- **Safety rules** - no secrets or licensed collateral, no hidden violations, no automatic tape-out, upload or spend.
- **Dirgha hook** - the receipt and gate that apply to the action.
