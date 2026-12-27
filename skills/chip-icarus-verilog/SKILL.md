---
name: chip-icarus-verilog
description: Use when Icarus Verilog (`iverilog`/`vvp`) is needed for event-driven Verilog/SystemVerilog compilation and self-checking simulation, including cocotb backends. About 3.8k GitHub stars checked 26 Dec 2026. Includes explicit top/outputs, failure-aware runs, and simulation receipts.
license: Apache-2.0
---

# Icarus Verilog simulation

## When to use

When you need a traditional Verilog compiler/simulator, broad behavioral testbench/PLI support, waveform/debug output, or a cocotb-supported verifier backend. Icarus complements Verilator's compiled and linting approach; it does not synthesize, route or perform DRC/LVS.

## Preconditions

- Pinned `iverilog` and consistently installed `vvp`; exact language standard/version, `-g2012` for SystemVerilog, supported constructs/notes, include paths/defines and testbench top.
- A self-checking testbench with assertions/scoreboard and deterministic `$finish` or externally bounded timeout. A wave dump is not pass/fail oracle and plain `$display("PASS")` is not independent proof unless assertions truly check behavior.
- Correct output/directory permissions and no implicit library name colliding across design versions.
- Tool GPL-2.0-or-later license details and runtime exceptions checked in `COPYING`/README; RTL/testbench/IP licenses checked separately.

Documented packages/source:

```bash
sudo apt-get install iverilog        # requires authorization; versions may lag
iverilog -V
vvp -V

# Source build from Git checkout; release tarballs may contain configure already:
git clone https://github.com/steveicarus/iverilog.git
cd iverilog
sh autoconf.sh
sh configure --prefix="$HOME/.local"  # documented shorthand configure/autoconf behavior
make -j "$(nproc)"
make install
```

The README points to `INSTALL.rst` for dependencies and special requirements. For native Windows observe the project's tool/runtime preference; WSL uses source builds. Verify installed versions do not shadow each other.

## Commands

```bash
mkdir -p build/icarus
iverilog -g2012 -Wall -Iinclude -DDEBUG=1 -s tb_top \
  -o build/icarus/tb_top.vvp \
  src/rtl.sv test/tb_top.sv 2>&1 | tee build/icarus/compile.log

# Run with a deterministic self-checking testbench; preserve cycle/test totals in its report.
timeout 120s vvp build/icarus/tb_top.vvp +waves \
  2>&1 | tee build/icarus/run.log

# Optional VVP path for cocotb or custom command protocol:
vvp -M "$(cocotb-config --lib-dir)" -m "$(cocotb-config --lib-entry vpi icarus)" \
  build/icarus/tb_top.vvp
```

- `-g2012` chooses the SV language generation; not all constructs are identical to simulators. `-s MODULE` chooses top; `-o FILE` chooses output; `-v`/`vvp -v` provide verbose diagnostics; `-l FILE` logs when command supports it.
- `timeout 120s` is a safety bound, not a passing result; 124 must fail the gate. Read `$fatal`/assertion failure count from the log and/or test-runner structured results; many simple simulations exit 0 even after an assertion message, so add explicit failure-count handling.
- VCD output should use a testbench like:

```verilog
initial begin
  $dumpfile("build/icarus/tb_top.vcd");
  $dumpvars(0, tb_top);
end
```

Include this only in simulation sources. `vvp` has no built-in seed option; any `+ntb_random_seed` or similar plusarg is testbench-defined and ignored unless the testbench reads it. `+waves` does nothing unless your tested TB/runtime understands that plusarg; confirm actual `.vcd`/`.fst` generation before citing it. Use `n` stop mode/`vpd` only following the simulator/help documentation for your version.

## Safety rules

- **Never submit/tape out/pay merely because `vvp` returned zero.** Complete RTL/formal/implementation/timing/DRC/LVS evidence and explicit accountable human approval are required.
- No unbounded simulations, forked host calls or arbitrary VPI/DPI without sandbox/resource bounds and review; compile options can load plugins/drivers.
- Never expose waveforms, internal node names, RTL or simulation command environment if confidential; no tokens/tokens-in-argv or unapproved log uploads.
- Do not compare floating timing/pins with inaccurate timing models or equate RTL simulation with post-layout timing behavior. Add gate-level/corner tests with valid models where available.
- Never delete the failing test, weaken assertions, or edit golden traces toward implementation without reviewed spec change and flag in receipts.
- Independent coverage/reset/X-propagation tests are needed for meaningful confidence. Always mark no-run/uninspected reports as `UNVERIFIED`.

## Dirgha hook — verification receipt

Store `chip_receipt` scope `<design>@<rev>:iverilog`, tool version/language, source hashes/defines/top, command plus runner/shims, all test/seed IDs, pass/fail/assertion and coverage counts, runtime/timeout, waveform/debug path and warning exceptions. Missing totals or failures blocks the next evidence gate.

`chip-design.tapeout` is a **hard** human gate for `tapeout:<design>@<rev>:sha256:<gds>` against a linked `human-review:<id>`, not a simulation-derived permission. An agent cannot self-approve.

**Source:** [README compilation/build details](https://github.com/steveicarus/iverilog#compiling-vvp-code-for-simulation), [Icarus project](https://steveicarus.github.io/iverilog/).
