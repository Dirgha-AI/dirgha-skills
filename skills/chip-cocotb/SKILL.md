---
name: chip-cocotb
description: Use when cocotb should provide Python-driven hardware testbenches with Verilator, Icarus and other supported simulators. About 2.6k GitHub stars checked 26 Dec 2026. Includes current Python-runner commands, independently checked assertions/seeds, coverage receipts and tape-out gates.
license: Apache-2.0
---

# cocotb Python verification

## When to use

For Python coroutine-based HDL drivers, monitors, assertions/scoreboards, randomized and protocol verification integrating a **separate supported simulator**. cocotb is not itself the Verilog compiler, simulator, synthesizer, physical layout tool or sole source of verified behavior.

## Preconditions

- Pinned Python environment and compatible simulator/simulator plugin. Supported simulator/version matrix from [cocotb install](https://docs.cocotb.org/en/stable/install.html), not only the tool names in an old tutorial.
- Source file list, HDL top, compile-vs-runtime arguments, plusarg/test selection, tests and regression runner tracked in the project. `PYTHONPATH` should be project-controlled not inherited unknown code.
- Independent reference model or spec-derived tests + explicit expected pass/fail counts; avoid using the same LLM output as both implementation and oracle without expert/design-owner review.
- Per-test timeouts, reset/clock setup, randomized-seed capture, coverage and failure handling. cocotb is BSD-3-Clause; simulator, Python, DUT/IP licences checked separately.

```bash
python3 -m venv .venv && . .venv/bin/activate
python -m pip install cocotb          # pin the reviewed version and lock it
python -m pip install cocotb-coverage # optional, only if coverage analysis needs it
cocotb-config --version
iverilog -V                            # or chosen supported simulator
```

Development source installs use Git LFS and the project's `nox`/contrib instructions, not an outdated `cocotbTestbench` package. Replace deprecated `cocotb.runner` imports with `cocotb_tools.runner` per [current runner docs](https://docs.cocotb.org/en/stable/runner.html).

## Commands

### Current Python runner

```python
# test_runner.py
import os
from pathlib import Path
from cocotb_tools.runner import get_runner

root = Path(__file__).resolve().parent

def test_top():
    sim = os.getenv("SIM", "icarus")
    runner = get_runner(sim)
    runner.build(
        sources=[root / "rtl/top.sv", root / "rtl/module.sv"],
        hdl_toplevel="top",
        build_args=["-g2012"] if sim == "icarus" else ["--timing", "-Wall"],
        always=True,
        build_dir=root / "build/cocotb",
        timescale=("1ns", "1ps"),
    )
    runner.test(
        hdl_toplevel="top",
        test_module="test_top",
        seed=42,
        build_dir=root / "build/cocotb",
        test_filter="test_protocol",
    )
```

```bash
mkdir -p build/cocotb
SIM=icarus PYTHONPATH="$PWD" pytest -q -s test_runner.py 2>&1 | tee build/cocotb/test.log
# Combine result XML only with a reviewed installed runner command, e.g.:
python -m cocotb_tools.combine_results --help
```

Use `test_module`, `test_filter`, `testcase`, `seed`/`RANDOM_SEED` and `waves=True` only according to the installed runner version; inspect the current `Runner.build/help` docs. The example's runner has many keyword-version differences, so resolve them against installed signatures before automation. A single generic flags list does not apply to both Icarus and Verilator.

Each `test_top.py` should use a supported clock driver such as `cocotb.clock.Clock(dut.clk, 10, unit="ns").start()`, awaited resets, transaction boundaries and explicit comparisons. Use `assert actual == expected, f"..."`, `@cocotb.test` and return only after outstanding drivers/monitors are resolved. `pass` alone checks nothing.

### Project-owned Makefile alternative

```bash
# A Makefile's documented exported variables override SIM=icarus only when intended.
make SIM=icarus TOPLEVEL_LANG=verilog TOPLEVEL=top MODULE=test_top \
  VERILOG_SOURCES="$PWD/rtl/top.sv $PWD/rtl/module.sv" 2>&1 | tee build/cocotb/make.log
```

Read `results.xml`, simulator log, failure count, actual pass totals and coverage/report outputs. `make` failing because tests failed is expected behavior; it is not a successful verification receipt. Keep random failure seeds for exact reproduction and do not simply rerun until green without recording the failure.

## Safety rules

- **No tape-out, purchase or external design upload without independent human gate and complete hardware evidence.** Test pass alone authorizes no fabrication.
- Limit untrusted Python/VPI/DPI execution and data read scope; simulation can invoke arbitrary host code and access environment secrets. Never send private designs/tests/logs to unapproved models or services.
- Do not blindly retry races/flaky random seeds, modify assertions to fit generated RTL, suppress silently-unawaited coroutines or use a stale binary (`always=True` or build hash required for changed sources).
- Validate test coverage: resets, illegal inputs, random stimulus, boundary cases, protocol backpressure, assertions, reference models. Coverage of statements is not requirements coverage.
- Runner wrap/consume symbols and constructs differ across simulator versions; `UNVERIFIED` until actually executed. Check generated files and test top are in isolated directory to prevent crossover.
- License/source attribution for reused test models, HDL, random data and IP. cocotb's licence does not license your DUT or proprietary simulation assets.

## Dirgha hook — verification receipt + mandatory tape-out wall

Produce `chip_receipt` scope `<design>@<rev>:cocotb`, exact runner command and Python/simulator/plugin versions, source/runner hashes, top, args, seeds, selected test list, assertion/test totals, failed/skipped totals, coverage and log/wave paths. `skipped`, no tests collected, timeout, zero assertions executed (unless reviewed directed tests), or hidden failure means no pass.

Nominate only independently-backed checks to `chip-design`. Tape-out action uses `chip-design.tapeout`, `tapeout:<design>@<rev>:sha256:<gds>` against a linked `human-review:<id>` and independent human design-owner review against the original spec. No test result is self-approval.

**Docs:** [tutorial](https://docs.cocotb.org/en/stable/first_steps.html), [runner](https://docs.cocotb.org/en/stable/runner.html), [Makefile variables](https://docs.cocotb.org/en/stable/building.html).
