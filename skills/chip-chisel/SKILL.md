---
name: chip-chisel
description: Use when Chisel is needed for Scala-based digital hardware generation and SystemVerilog emission; about 4.9k GitHub stars checked 26 Dec 2026. Includes project/test commands, generated-RTL receipt, source checks and downstream simulation/physical-flow gates.
license: Apache-2.0
---

# Chisel hardware generation

## When to use

When a parameterizable digital design benefits from Scala types/expressions, reusable generators, circuit elaboration, and the Chisel→FIRRTL→firtool path. Chisel is a Scala library/compiler plugin, not a P&R tool, analog designer, or evidence that generated hardware meets its specification.

## Preconditions

- A pinned Scala/JDK/Chisel/plugin combination, matching firtool, and reproducible build file. For nontrivial projects, use an existing [Chisel template](https://github.com/chipsalliance/chisel-template) or an organization-owned Mill/SBT layout; do not blindly run arbitrary downloaded examples.
- JDK 17+ recommended by current docs. Version 7.2.0 was documented in the current README but **record the project's own version**, not a moving example.
- BSD/Apache-compatible source/IP scan for generator inputs and emitted macros; Chisel is Apache-2.0, other dependencies differ.
- A reviewed RTL interface/clock/reset/parameter contract and generators plus a convergence check for elaboration size.

Current [installation](https://www.chisel-lang.org/docs/installation) offers Scala CLI for small examples; more complex projects need explicit JDK/build-tool management:

```bash
scala-cli --version
scala-cli chisel-example.scala  # only after downloading/inspecting the documented example
java -version
sbt --version
```

Project `build.sbt` must include both library and compiler plugin:

```scala
scalaVersion := "2.13.16"         // Example only: match chosen release's compatibility table.
val chiselVersion = "7.2.0"
addCompilerPlugin("org.chipsalliance" % "chisel-plugin" % chiselVersion cross CrossVersion.full)
libraryDependencies += "org.chipsalliance" %% "chisel" % chiselVersion
```

## Commands

```bash
sbt test 2>&1 | tee build/chisel-tests.log
# Application-specific main class, never a blind guessed command:
sbt 'runMain chip.GenerateTop --target-dir build/generated' 2>&1 | tee build/chisel-generate.log
# Or follow repository-owned Mill targets, e.g. ./mill <module>.runMain ... after checking build scripts.
```

Confirm firtool configuration (`CHISEL_FIRTOOL_PATH` or `chisel.firtool.path` to the **`bin` directory containing `firtool`**, as the current install guide specifies) and emitted files; recent Chisel manages/downloads a matching firtool normally. Inspect lock files and binary provisioning in your isolated environment.

Then lint and simulate **emitted hardware** with a supported simulator:

```bash
EMITTED="$PWD/build/generated/Top.sv"
test -s "$EMITTED"
verilator --lint-only -Wall --top-module Top "$EMITTED" 2>&1 | tee build/chisel-lint.log
# Test through the project's reviewed harness/module/file list rather than assuming module name.
# Use chip-verilator, chip-icarus-verilog or chip-cocotb next, then chip-design/chip-yosys.
sha256sum "$EMITTED" build.sbt project/*.scala src/main/scala/*.scala 2>/dev/null > build/chisel-inputs.sha256
```

No `sbt run` command is universal. Make the main class and generator parameterization explicit before executing. Chisel test frameworks must not serve as the sole oracle of code generated from the same mistaken specification.

## Safety rules

- **Never tape out or pay for fabrication without independent design-owner approval of exact generated/reviewed RTL and GDS hash.**
- Do not run unreviewed SBT/Mill/Scala code or downloaded dependencies with host credentials/network access; generators and buildfiles execute arbitrary code. Keep generated sources isolated and track source-to-output hashes.
- Do not change a public module/port/clock/reset contract emitted from parameterized generation without interface/interface-backward compatibility review.
- Elaboration success, Scala compile, compiler firtool warnings and RTL test pass are distinct evidence; save all logs, define unsupported warning handling, and no suppressed errors.
- Do not send private generator sources or generated netlists to unapproved APIs. Check licences for Chisel dependencies, IP sources and output fragments independently.
- Verify physically significant constraints/retimed logic/memories in the synthesis/P&R flow; a structural generator is no timing signoff.

## Dirgha hook — receipt + hard-gated tape-out

Emit `chip_receipt` scope `<design>@<rev>:chisel-elaborate`, recording Chisel/Scala/JDK/firtool/tool lock, generator status, source parameters, emitted RTL hashes, synthesis/simulation tests, lint warnings, seed/config reproducibility, source licence, unresolved/blackbox modules.

`chip-design.tapeout` remains hard-gated by `tapeout:<design>@<rev>:sha256:<gds>` against `human-review:<id>` with a named human design owner. The design owner requires independent test evidence; local compiler success never approves it.

**Source:** [Chisel README](https://github.com/chipsalliance/chisel#build-your-own-chisel-projects), [install](https://www.chisel-lang.org/docs/installation).
