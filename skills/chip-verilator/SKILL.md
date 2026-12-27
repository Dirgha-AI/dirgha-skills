---
name: chip-verilator
description: Use when Verilator should provide compiled Verilog/SystemVerilog simulation, assertions, coverage and strict lint before RTL-to-GDSII. About 4.2k GitHub stars checked 26 Dec 2026. Includes concrete lint/build/regression commands and failure-aware verification receipts.
license: Apache-2.0
---

# Verilator simulation and lint

## When to use

For fast compiled simulation of synthesizable Verilog/SystemVerilog and a broad supported simulation subset, C++/SystemC harnesses, assertions/coverage, and `--lint-only`. It is cycle-based and historically two-state; this is not general event-driven analog/timing simulation or a physical signoff tool.

## Preconditions

- Pinned [Verilator](https://verilator.org/guide/latest/) version, C++ compiler, Make, Perl/Python/help2man as required by installation path. Determine support for RTL/SystemVerilog constructs, scheduling and assertions; `--timing` may help simple testbench delays but doesn't cover every dynamic feature.
- Explicit `--top-module`, source/include/define order, lint exemption policy, seeds and deterministic harness termination. Separate synthesis RTL and testbench lists.
- Version install: distro binary is quickest, but can be old. `sudo apt-get install verilator` or macOS `brew install verilator` only when authorized. See [quick install](https://verilator.org/guide/latest/install.html#quick-install).
- Understand [licence](https://verilator.org/guide/latest/copyright.html): Verilator source LGPL-3.0-only or Artistic-2.0; output/harness/IP terms checked independently.

Documented source path (read the guide before executing):

```bash
git clone https://github.com/verilator/verilator
cd verilator
git checkout REVIEWED_TAG  # select a documented, reviewed compatible release tag
unset VERILATOR_ROOT         # only for a deliberately non-in-tree configure/local install
autoconf
./configure --prefix="$HOME/.local"
make -j "$(nproc)"
make test
make install
```

An in-tree build has a different `VERILATOR_ROOT` setup; do not mix env docs indiscriminately. Pinned official binary suites are often easier for agents.

## Commands

```bash
mkdir -p build/verilator
verilator --version
verilator --lint-only -Wall --top-module top -Isrc -DDEBUG=0 \
  src/pkg.sv src/rtl.sv 2>&1 | tee build/verilator/lint.log

# Simple self-checking testbench using supported delays; this creates obj_dir executable.
verilator --binary --timing -Wall --assert --coverage \
  --top-module tb --Mdir build/verilator/obj_tb \
  src/pkg.sv src/rtl.sv test/tb.sv 2>&1 | tee build/verilator/build.log
build/verilator/obj_tb/Vtb +verilator+seed+42 2>&1 | tee build/verilator/test.log

# A C++ harness uses generated headers/Vtop; --binary supports compatible C++ src as documented.
verilator -cc --exe --build --timing -Wall -assert --coverage \
  --top-module top --Mdir build/verilator/obj_cpp \
  src/pkg.sv src/rtl.sv test/sim_main.cpp 2>&1 | tee build/verilator/cpp-build.log
build/verilator/obj_cpp/Vtop

# If you need the framework command separately:
make -C build/verilator/obj_cpp -f Vtop.mk
```

Check log test totals/failure assertions, runtime completion (not timeout), `coverage.dat` and human-reviewed coverage goals using appropriate `verilator_coverage` commands. Verilator's runtime seed plusarg is `+verilator+seed+<value>`; other plusargs such as `+ntb_random_seed` are testbench-defined and ignored unless the testbench reads them. Record the actual accepted seed mechanism. `--assert` checks supported assertions, not specification truth. Gate on explicit harness nonzero failure return plus scanned/report totals, rather than mere executable presence.

Lint may produce meaningful fatal warnings with `-Wall`. Quarantine a justified exception in `--Wno-...` only with reason/owner; never globally silence everything for a clean code review.

## Safety rules

- **No tape-out/upload/spend without explicit human design-owner approval and exact artifact verification after independent physical/signoff gates.**
- Treat generated C++ and any SystemC/DPI code as executable code: inspect/sandbox, limit runtime/resources and avoid imports from untrusted files.
- Trace only necessary signals; waveforms can contain private protocol/data. Do not upload VCD/FST/logs/RTL to unapproved services. No credentials in harness environment.
- Use a `.vlt` waiver file with line-specific/meaningful justification, not blanket warning suppression. Save baseline hashes and label coverage accumulations across versions carefully.
- Validate unsupported scheduling, delays, `fork/join`, bidirectional tri-states, four-state semantics, interfaces and DPI against supported documentation. Do not reason from one solver output to silicon.
- `--binary`/`--build` requires a compatible toolchain; version/compile failure is `UNVERIFIED`, not green.

## Dirgha hook — verification receipt

Store `chip_receipt` scope `<design>@<rev>:verilator` with exact command, source/buildfile hashes, include/defines, mode/version, test/seed/coverage logs, report totals, result `pass|fail|bounded`, warning exemptions/trace retention and missing coverage. Independent reference checks are required.

Lint/simulation receipts nominate physical work only; they never authorize tape-out. Any submission uses `chip-design.tapeout` + `tapeout:<design>@<rev>:sha256:<gds>` against a linked `human-review:<id>` and independent design-owner review. No test pass is self-approval.

**Docs:** [simulation](https://verilator.org/guide/latest/simulating.html), [executable command](https://verilator.org/guide/latest/verilating.html), [warnings](https://verilator.org/guide/latest/warnings.html).
