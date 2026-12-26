---
name: chip-amaranth
description: Use when Amaranth should describe synthesizable digital hardware in Python, run its simulation/elaboration flow and convert to Verilog for chip-design. About 2.2k GitHub-star mirror checked 26 Dec 2026; upstream now develops on GitLab. Includes generated-RTL verification and tape-out safety.
license: Apache-2.0
---

# Amaranth Python HDL

## When to use

For Python-level construction/elaboration of synchronous digital logic, interfaces/platforms and synthesizable conversion to Verilog/other supported output, followed by external simulation/synthesis/P&R. It is not CPython-on-silicon, a general Python compiler, or a foundry signoff tool.

## Preconditions

- Python venv and an exact, locked [Amaranth](https://amaranth-lang.org/docs/amaranth/latest/install.html) release. The GitHub repository is explicitly a permanent mirror; canonical development is on GitLab (see README). Use the correct source location for issue/contribution workflows.
- Python 3.9+ for source builds observed in current docs; released packages may declare different requirements—inspect package metadata. Yosys/YosysWASM (and required native backend) and a C++ toolchain can be needed for supported conversion/simulation paths; do not confuse language simulation with Yosys mapping.
- Project modules, top ports/domains, memory/reset behavior and no unsupported non-synthesizable Python runtime logic mistaken for a synthesized block.
- Platform files and pin/clock constraints: Amaranth platform definitions are not ASIC PDK/IO constraints.

Install **from the official package** in a local environment (no sudo):

```bash
python3 -m venv .venv && . .venv/bin/activate
python -m pip install --upgrade amaranth
python -c 'import amaranth; print(amaranth.__version__)'
```

For development use the repository's [Git LFS + `.gitmodules` + `pdm install -d`](https://amaranth-lang.org/docs/amaranth/latest/install.html#development-snapshot) instructions. PyPI is `amaranth`, not the archived old `amaranth-3` name.

## Commands

```python
# project_export.py — an illustrative supported Verilog.convert recipe.
from amaranth import Elaboratable, Module, Signal
from amaranth.back import verilog

class Example(Elaboratable):
    def __init__(self):
        self.inp = Signal(8)
        self.out = Signal(8)
    def elaborate(self, platform):
        m = Module()
        m.d.sync += self.out.eq(self.inp)
        return m

dut = Example()
with open("build/example.v", "w") as f:
    f.write(verilog.convert(dut, name="example", ports=[dut.inp, dut.out]))
```

```bash
mkdir -p build
python project_export.py 2>&1 | tee build/amaranth-export.log
python -m pytest -q tests 2>&1 | tee build/amaranth-unit.log
# Or use project's documented amaranth.sim.Simulator/pysim test entrypoint with explicit end time.
# If the CLI was deliberately configured with design.main and Yosys support:
python -m amaranth.cli --help
python -m amaranth.cli generate -t v build/top.v   # only when __main__.main exists
```

Next run a supported external simulator/linter on the generated netlist, then synthesis. Preserve the generated top, package locks, generator script and file manifest. `yosys` may be used through `amaranth.back` transformations in specific project pipelines, but its ASIC mapping must still use a supported library set.

## Safety rules

- **Never tape out, submit, upload or purchase based only on Python elaboration or HDL output.** Exact candidate GDS must be reviewed and human-approved.
- Never execute an unreviewed `__main__.main`, platform package or remote toolchain with access to secrets. Python code can perform arbitrary host I/O during elaboration; sandbox and bound it.
- Do not infer correctness because generated Verilog compiles. Check clock/reset behavior, synchronous semantics, inferred memories, bus protocol, widths/signs and external reference behavior.
- Don't supply proprietary designs to unapproved hosted models/tools. Check project/package/IP licence; Amaranth is BSD-2-Clause, dependencies differ.
- Simulation using one implementation/pysim or Verilog backend may differ in unsupported constructs. Validate synthesis warning, netlist equivalence and actual target flow.
- Track mirror/canonical statuses honestly; no claim that the GitHub mirror is archived or abandoned.

## Dirgha hook — receipt + hard gate

Issue `chip_receipt` scope `<design>@<rev>:amaranth-generate`, including Python/Amaranth/Yosys/C++ versions, platform/generator arguments, package lock, emitted-Verilog hash, simulation independent assertions/coverage and generated memory/cell list. Mark exact conversion/language and constraints assumptions and unverified properties.

Physical signoff requires `chip-design` and `chip-yosys` receipts. Gate any upload/purchase through `chip-design.tapeout` main scope `tapeout:<design>@<rev>:sha256:<gds>`, a `human-review:<id>` linked to exact-candidate independent design-owner evidence. No live gate integration is asserted.
