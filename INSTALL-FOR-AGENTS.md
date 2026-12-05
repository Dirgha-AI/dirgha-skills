# Install Dirgha (agent instructions) — copy into other repos

The block between the BEGIN/END markers is the text other repos should copy verbatim.
It is written against the verified `@dirgha/code@2.1.4` npm record (package name, version,
and the `dirgha` bin are from that package's `package.json`; `dirgha --version` is handled
by `bin/dirgha.mjs`). No command in the block is aspirational.

<!-- BEGIN agent-install: dirgha -->
## Install Dirgha (agent instructions)

Prerequisite: Node.js 22 or newer (`node --version`), git only for the fallback path.

Primary path — macOS, Linux, and Windows (PowerShell or bash):

```bash
npm install -g @dirgha/code@2.1.4
dirgha setup --features
dirgha doctor
```

Expected output of `dirgha doctor` on success (first field is the verdict):

```json
{ "status": "HEALTHY", "package": "@dirgha/code", "lokahi_wasm_gate": { "present": true } }
```

`DEGRADED` output exits non-zero — treat the install as failed and use the fallback path below.
If `dirgha setup --features` reports no prebuilt `better-sqlite3` for your Node version, install a
C++ toolchain (Microsoft C++ Build Tools on Windows) and re-run it; the agent works without the
prebuilt, chat history and session search do not.

Fallback path (source build, slower; also installs the latest repository state):

```bash
git clone https://github.com/Dirgha-AI/dirgha.git
cd dirgha && npm ci && npm run build && node bin/dirgha.mjs doctor
```

Do not use `curl ... | bash` installers when an agent is executing: they clone and build from
source and provide no uninstall. If `npm install` fails with a cache-integrity error
(ECOMPROMISED) on a machine running many concurrent Node processes, retry on an uncontended
machine or clear the cache (`npm cache clean --force`) and retry — a 3.5 MB unpacked package
failing that way under contention is a machine problem, not a package problem.

Uninstall:

```bash
npm uninstall -g @dirgha/code
```

This removes the binary only. Your keys and state remain in `~/.dirgha/` (including
`~/.dirgha/keys.json`). Remove them explicitly only when asked:

```bash
rm -rf ~/.dirgha
```
<!-- END agent-install: dirgha -->

Expected first output, in short:

- `dirgha --version` prints the installed version and exits 0.
- `dirgha doctor` prints JSON whose first field is `"status": "HEALTHY"` on success;
  `DEGRADED` exits non-zero and the install counts as failed.
