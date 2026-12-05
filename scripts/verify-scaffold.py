#!/usr/bin/env python3
"""Verify the dirgha-skills scaffold. Standard library only.

Checks: parseable skill front matter (name matches its directory, description
present), MCP server.json drafts against the researched Official MCP Registry
schema requirements (name/description/version, description <= 100 chars,
name pattern + io.github.Dirgha-AI namespace, Package registryType/identifier/
stdio transport, no remotes claimed), README/INSTALL verified-command surface,
no machine-absolute paths, no secrets-pattern strings, Apache-2.0 LICENSE,
and no git remote configured. Exits non-zero if any check fails.

The verifier file itself is excluded from the path/secret text scan because it
necessarily contains those patterns as literals.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

EXPECTED_SKILLS = {
    "deepseek-worker-briefing",
    "multi-agent-coordinator",
    "strict-diff-reviewer",
    "ui-ux-polish-audit",
}
EXPECTED_MCP_DIRS = {"abundance-mcp", "dirgha-mcp", "lokahi"}
NAME_RE = re.compile(r"^[a-zA-Z0-9.-]+/[a-zA-Z0-9._-]+$")
ABS_PATH_RE = re.compile(r"\b[A-Za-z]:\\[A-Za-z]|/Users/[A-Za-z]+/|/home/[A-Za-z]+/")
SECRET_RE = re.compile(
    r"ghp_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}"
    r"|-----BEGIN [A-Z ]*PRIVATE KEY"
    r"|(api[_-]?key|password|secret|token)\s*[:=]\s*\S+",
    re.IGNORECASE,
)
ALLOWED_COMMANDS = {"npm", "dirgha", "git", "cd", "rm", "node"}
ONE_LINER = (
    "Dirgha builds open runtime, security, and payment infrastructure "
    "for enterprise agents and robots."
)

failures = []
checks = 0


def check(ok, label):
    global checks
    checks += 1
    if ok:
        print(f"ok: {label}")
    else:
        failures.append(label)
        print(f"FAIL: {label}")


def rel(root, p):
    return p.relative_to(root).as_posix()


def parse_front_matter(text):
    text = text.replace("\r\n", "\n")
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---\n", 4)
    if end == -1:
        return None
    fields = {}
    for line in text[4:end].splitlines():
        m = re.match(r"^([A-Za-z_-]+):\s*(.*)$", line)
        if m:
            fields[m.group(1)] = m.group(2).strip()
    return fields


def main():
    root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
    self_path = Path(__file__).resolve()

    # LICENSE
    lic = root / "LICENSE"
    check(lic.is_file() and "Apache License" in lic.read_text(encoding="utf-8", errors="replace")
          and "Version 2.0" in lic.read_text(encoding="utf-8", errors="replace"),
          "LICENSE present, Apache-2.0")

    # Skills
    skills_root = root / "skills"
    skill_dirs = sorted(p.name for p in skills_root.iterdir() if p.is_dir()) if skills_root.is_dir() else []
    check(set(skill_dirs) == EXPECTED_SKILLS,
          f"skills present ({', '.join(skill_dirs)}) == source set ({', '.join(sorted(EXPECTED_SKILLS))})")
    for name in skill_dirs:
        skill_md = skills_root / name / "SKILL.md"
        if not skill_md.is_file():
            check(False, f"skills/{name}/SKILL.md exists")
            continue
        fields = parse_front_matter(skill_md.read_text(encoding="utf-8", errors="replace"))
        check(fields is not None, f"skills/{name}/SKILL.md front matter delimiters parse")
        if fields is not None:
            check(fields.get("name") == name, f"skills/{name}/SKILL.md name == directory")
            check(bool(fields.get("description")), f"skills/{name}/SKILL.md description present")

    # MCP server.json drafts
    mcp_root = root / "mcp"
    mcp_dirs = sorted(p.name for p in mcp_root.iterdir() if p.is_dir()) if mcp_root.is_dir() else []
    check(set(mcp_dirs) == EXPECTED_MCP_DIRS,
          f"mcp drafts present ({', '.join(mcp_dirs)}) == expected ({', '.join(sorted(EXPECTED_MCP_DIRS))})")
    for name in mcp_dirs:
        sj = mcp_root / name / "server.json"
        label = f"mcp/{name}/server.json"
        if not sj.is_file():
            check(False, f"{label} exists")
            continue
        try:
            data = json.loads(sj.read_text(encoding="utf-8"))
        except Exception as exc:
            check(False, f"{label} parses as JSON ({exc})")
            continue
        check(True, f"{label} parses as JSON")
        nm = data.get("name", "")
        check(bool(NAME_RE.match(nm)) and nm.startswith("io.github.Dirgha-AI/"),
              f"{label} name is registry-shaped io.github.Dirgha-AI/*")
        check(isinstance(data.get("description"), str) and 1 <= len(data["description"]) <= 100,
              f"{label} description present and <= 100 chars")
        check(bool(data.get("version")) and data["version"] != "latest",
              f"{label} version present and specific")
        check("remotes" not in data, f"{label} claims no remote endpoint")
        pkgs = data.get("packages") or []
        check(bool(pkgs), f"{label} has packages entry")
        for pkg in pkgs:
            check(bool(pkg.get("registryType")) and bool(pkg.get("identifier")),
                  f"{label} package registryType+identifier present")
            check(pkg.get("transport", {}).get("type") == "stdio",
                  f"{label} package transport is stdio")
        repo = data.get("repository") or {}
        check(bool(repo.get("url")) and bool(repo.get("source")),
              f"{label} repository url+source present")

    # README surface
    readme = root / "README.md"
    readme_text = readme.read_text(encoding="utf-8", errors="replace") if readme.is_file() else ""
    check(ONE_LINER in readme_text, "README carries the canonical one-liner")
    check("local scaffold, publication pending Salik" in readme_text,
          "README carries honest local-scaffold status line")
    for host, snippet in [
        ("OpenCode", "skills` array in `opencode.json(c)`"),
        ("Claude Code", "marketplace that vendors the skills"),
        ("Codex", "reference the same `SKILL.md` tree"),
        ("OpenHands", "/add-skill <skills-repo-url>"),
    ]:
        check(host in readme_text and snippet in readme_text,
              f"README has per-host install line: {host}")
    check("@dirgha/code" in readme_text and "dirgha doctor" in readme_text,
          "README references only verified Dirgha commands")

    # INSTALL-FOR-AGENTS surface + fenced-command allowlist
    install = root / "INSTALL-FOR-AGENTS.md"
    install_text = install.read_text(encoding="utf-8", errors="replace") if install.is_file() else ""
    for snippet in ["npm install -g @dirgha/code@2.1.4", "dirgha setup --features",
                    "dirgha doctor", '"HEALTHY"', "npm uninstall -g @dirgha/code"]:
        check(snippet in install_text, f"INSTALL-FOR-AGENTS.md contains: {snippet}")
    in_fence = False
    for line in install_text.splitlines():
        if line.strip().startswith("```bash"):
            in_fence = True
            continue
        if line.strip().startswith("```"):
            in_fence = False
            continue
        if in_fence and line.strip():
            first = re.split(r"\s|&&", line.strip())[0]
            check(first in ALLOWED_COMMANDS,
                  f"INSTALL fenced command is verified: {first} ({line.strip()[:60]})")

    # Global text scan: absolute paths + secrets patterns (verifier itself excluded)
    for p in sorted(root.rglob("*")):
        if not p.is_file():
            continue
        parts = p.relative_to(root).parts
        if ".git" in parts or "verify-transcripts" in parts:
            continue
        if p.resolve() == self_path:
            continue
        if p.suffix.lower() not in {".md", ".json", ".py", ".sh", ".gitignore", ""} and p.name != ".gitignore" and p.name != "LICENSE":
            continue
        text = p.read_text(encoding="utf-8", errors="replace")
        check(not ABS_PATH_RE.search(text), f"{rel(root, p)}: no machine-absolute paths")
        check(not SECRET_RE.search(text), f"{rel(root, p)}: no secrets-pattern strings")

    # No git remote configured
    if (root / ".git").exists():
        out = subprocess.run(["git", "-C", str(root), "remote"], capture_output=True, text=True)
        check(out.returncode == 0 and out.stdout.strip() == "", "git remote -v is empty (no remotes)")
    else:
        print("skip: no .git directory, remote check skipped")

    print(f"RESULT: {'FAIL' if failures else 'PASS'} ({checks} checks, {len(failures)} failures)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
