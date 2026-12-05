# Install-proof harness — zero-M5-g2

Local, offline proof that the fixed `multi-agent-coordinator` skill bytes reach
the four harness skill directories and — for Dirgha — are discovered by the real
CLI and passed by its skill-scanner.

This directory contains:

- `harness.sh` — the four-leg harness (bash, coreutils only, `set -euo pipefail`).
- `transcript-local-2026-12-05.txt` — the exact run on `dirgha-server`.

**Scope.** This is a *local-bytes* proof: placement, hash equality, Dirgha CLI
discovery, and the Dirgha scanner verdict. It is **not** the public
stranger-install proof. The public `npx skills add` leg and the agent-level
"does the skill actually load / trigger" step are still Salik-gated (see the
runbook below).

## What it proves

| Leg | Mechanism | Assertion |
|---|---|---|
| OpenCode | `multi-agent install opencode` with `HOME=<temp>` | `<temp>/.config/opencode/skills/multi-agent-coordinator/SKILL.md` exists and sha256 == canonical |
| Claude Code | `multi-agent install claude-code` with a separate `HOME=<temp>` | `<temp>/.claude/skills/multi-agent-coordinator/SKILL.md` exists and hash-equal |
| Codex | `multi-agent install opencode --target <temp>/.agents/skills/multi-agent-coordinator` | target path exists and hash-equal — **`--target` proof, not a native host alias** |
| Dirgha | manual copy to `<temp>/.dirgha/skills/multi-agent-coordinator/SKILL.md`, then `node bin/dirgha.mjs skills list` and `skills audit` with `HOME=<temp>` | the CLI lists the skill as `[user]` **and** the scanner returns `allow`/`warn` (a `block` is a reported FAIL, never bypassed) |

The canonical hash is frozen in the harness:

```
4aeb7b215f26c7e3a3425748c6b2425ccef037dc7c383270addd44682c4e0fd4
```

History: the 2026-12-05 transcript recorded the prior frontmatter at
`a89ea33a…`. On 2026-12-06 the coordinator description was rewritten to start
with "Use when", so the frozen hash was re-pinned to `4aeb7b21…`. A fresh
four-leg run needs the rebuilt binary and a Linux host; the local Windows
attempt on 2026-12-06 failed because the available `multi-agent` binary embeds
the old skill bytes and the HOME path mapping did not register as user-scoped.

## Run

The harness builds nothing and installs nothing. Supply the already-built
artifacts:

```bash
bash scripts/install-proof/harness.sh \
  --skills-src /path/to/dirgha-skills \
  --binary /path/to/multi-agent \
  --dirgha-cli /path/to/dirgha/bin/dirgha.mjs
```

Optional flags: `--node <name>` (default `node`), `--keep` (keep the temp tree
and print its path). Exit `0` only when every named check passes; `1` if any
leg fails.

**Temp-HOME method.** One `mktemp -d` root; each leg gets its own `home-*`
subdirectory under it. The real `HOME` is never written to, and the harness
refuses to run if the temp root resolves inside it. The recorded run used the
default cleanup mode (no `--keep`), so the temp tree was removed at exit. Every
run uses a fresh temp root, so re-running is idempotent.

## Build provenance for the recorded run

Recorded on `dirgha-server` (`srv1215542`, Linux x86_64) on 2026-12-05.

| Artifact | Source | Build |
|---|---|---|
| `multi-agent` | `git archive` of `multi-agent@fa915ac6a46efc6ce6682dae1b68103aad866fdc` (tar sha256 `27009e5e…63a7da8`) | `cargo build --release --locked`, cargo/rustc 1.100.1, exit 0; binary sha256 `53c208d6…e76cee` |
| Dirgha CLI | `git archive` of the monorepo worktree at `5a37021` (tar sha256 `ba6e8e5c…d65411`) | `npm run build` (tsc 5.9.3, node 22.23.5, npm 10.9.9), exit 0; `bin/dirgha.mjs` sha256 `027e2479…3cc824` |

The harness itself ran from sha256 `029ad743…2eb63e`. `node_modules` for the
Dirgha build was symlinked from the existing
`/root/dirgha-test/dirgha/node_modules` (same `package-lock.json` sha256
`690f2b1f3a5ef2f4556284c5a5bd8b1565c715dae27d7dc42c36a7fa3eaeef13`); the
node_modules-symlink precedent is disclosed because the server disk was at 99%
and a fresh install would have been both wasteful and a network install. The
shared `ink-text-input` patch was already applied, so the build did not rewrite
it.

**One harness fix during the proof.** The first run classified the Dirgha skill
as `project` because it ran `dirgha skills list` from the temp HOME itself. The
leg is user-global (`HOME=<temp>`), so the harness now runs the CLI from a
neutral cwd. Skill bytes were never touched; the fix is in the harness only.
The committed transcript is the all-pass run after that fix.

## Salik runbook — one real public leg (NOT EXECUTED)

**Not executed in this milestone.** It requires:

1. these bytes to be pushed to the public repository, and
2. a person at the keyboard for the `npx` leg.

Do not run this before the push: the public repo would serve old bytes.

### 1. Throwaway HOME

```bash
PROOF_HOME="$(mktemp -d)"
```

### 2. Try the long form first (doc-verified)

```bash
HOME="$PROOF_HOME" DISABLE_TELEMETRY=1 \
  npx --yes skills add Dirgha-AI/dirgha-skills --skill multi-agent-coordinator -a opencode
```

### 3. Then try the `@skill` shorthand

```bash
HOME="$PROOF_HOME" DISABLE_TELEMETRY=1 \
  npx --yes skills add Dirgha-AI/dirgha-skills@multi-agent-coordinator -a opencode
```

Run the forms in *separate* throwaway HOMEs, or remove the installed directory
between tries, so the second run is not rejected as already-installed.

`DISABLE_TELEMETRY=1` opts out of the skills CLI's anonymous install telemetry
that generates the `skills.sh` listing. Print it in the release notes; do not
hide the opt-out.

### 4. What proves success

For OpenCode, the installed file must be exactly:

```
$PROOF_HOME/.config/opencode/skills/multi-agent-coordinator/SKILL.md
```

and its hash must be:

```bash
sha256sum "$PROOF_HOME/.config/opencode/skills/multi-agent-coordinator/SKILL.md"
# 4aeb7b215f26c7e3a3425748c6b2425ccef037dc7c383270addd44682c4e0fd4
```

The CLI's own success line is quoted with the hash; a success line without the
hash is not evidence on its own. For Claude Code, repeat with
`-a claude-code` and check `$PROOF_HOME/.claude/skills/multi-agent-coordinator/SKILL.md`.
The Codex leg, if included, is the documented `--target` path
`$PROOF_HOME/.agents/skills/multi-agent-coordinator/SKILL.md`; it is not a
native host alias. The Dirgha leg stays the manual copy + `dirgha skills list`
+ `dirgha skills audit` shown by the harness — the public CLI does not install
into `.dirgha`.

### 5. skills.sh page re-check

After the first real install (telemetry enabled), re-fetch:

```bash
curl -sS -o /dev/null -w '%{http_code}\n' https://skills.sh/dirgha-ai/dirgha-skills
```

`404` means no listing yet. Only after it resolves should the `skills.sh` badge
be added to the README. MCP directories (MCP Registry, Smithery, Glama) are
category errors for a skill; do not submit there.

### 6. Paste, then publish only the winner

Paste the command and output **verbatim** into the release-notes draft. If one
form fails, publish only the form that worked; delete the loser from every
draft. Do not paraphrase a hash or a path.

### 7. Still required for G2, beyond this harness

A successful install is placement, not activation. G2 also needs the agent to
actually load and use the skill (a trigger prompt in OpenCode/Claude Code).
This milestone proves placement and Dirgha discovery only; the trigger run is
part of Salik's public-leg step and must be reported separately.
