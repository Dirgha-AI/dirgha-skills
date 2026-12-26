#!/usr/bin/env python3
"""Verify the dirgha-skills scaffold. Standard library only.

Checks: parseable skill front matter (name matches its directory, description
present, trigger-first, and <= 500 chars; the coordinator frontmatter is exactly
name+description; every other skill carries no version/platforms/triggers keys;
the coordinator body makes no daemon/gateway/webhook/server-sent/ACP claims;
each saas-* skill carries the when-to-use, preconditions, CLI+API commands,
safety-rules and Dirgha-hook sections), accessible SVG graphics (XML, role,
title, description, and matching README alt text), MCP server.json drafts
against the researched Official MCP Registry schema requirements
(name/description/version, description <= 100 chars, name pattern +
io.github.Dirgha-AI namespace, Package registryType/identifier/stdio transport,
no remotes claimed), README/INSTALL verified-command surface (published status
line, skill count, skills-CLI install, SaaS library link), the SaaS skills
index (categories, inclusion criteria, every saas-* skill linked), no
machine-absolute paths, no secrets-pattern strings, Apache-2.0 LICENSE, and
the published origin remote (an explicit counted skip in a .git-less scaffold
export). Exits non-zero if any check fails.

The verifier file itself is excluded from the path/secret text scan because it
necessarily contains those patterns as literals.
"""
import json
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

EXPECTED_SKILLS = {
    "acquisition-readiness-audit",
    "aeo-geo-playbook",
    "ai-native-build-log",
    "ai-training-index",
    "android-device-testing",
    "business-plan-template",
    "category-positioning-sop",
    "content-strategy-framework",
    "deep-work-protocol",
    "deepseek-worker-briefing",
    "dirgha-integrations",
    "doing-content-right-sop",
    "growth-hacking-loop",
    "lean-startup-method",
    "multi-agent-coordinator",
    "openaeo",
    "post-eval",
    "product-demo-video",
    "scaling-up-framework",
    "strict-diff-reviewer",
    "traction-channel-prioritization",
    "ui-ux-polish-audit",
    "unicorn-pattern-analysis",
    "vc-scouting-eval",
    "sancho",
    "labs",
    "finetune-qlora",
    "dataset-review",
    "eval-gate",
    "model-card",
    "distill-teacher",
    "chip-design",
    "chip-yosys",
    "chip-chisel",
    "chip-amaranth",
    "chip-verilator",
    "chip-icarus-verilog",
    "chip-cocotb",
    "chip-sky130",
    "chip-openroad",
    "chip-librelane",
    "chip-klayout",
    "chip-magic",
    "chip-xschem",
    "saas-aws",
    "saas-gcp",
    "saas-azure",
    "saas-kubernetes",
    "saas-docker",
    "saas-github-actions",
    "saas-gitlab-ci",
    "saas-terraform",
    "saas-okta",
    "saas-entra-id",
    "saas-hashicorp-vault",
    "saas-datadog",
    "saas-splunk",
    "saas-jira",
    "saas-servicenow",
    "saas-slack",
    "saas-snowflake",
    "saas-postgres",
    "saas-openai",
    "saas-bedrock",
    "saas-vertex-ai",
    "saas-ollama",
    "saas-vllm",
    "saas-mcp",
    "saas-auth0",
    "saas-keycloak",
    "saas-google-workspace",
    "saas-spire",
    "saas-azure-key-vault",
    "saas-gcp-kms",
    "saas-1password",
    "saas-doppler",
    "saas-jenkins",
    "saas-azure-devops",
    "saas-argocd",
    "saas-prometheus",
    "saas-grafana",
    "saas-opentelemetry",
    "saas-sentry",
    "saas-pagerduty",
    "saas-linear",
    "saas-confluence",
    "saas-notion",
    "saas-teams",
    "saas-databricks",
    "saas-bigquery",
    "saas-mongodb",
    "saas-stripe",
    "saas-adyen",
    "saas-salesforce",
    "saas-hubspot",
    "saas-netsuite",
    "saas-workday",
    "saas-quickbooks",
    "saas-xero",
    "saas-intune",
    "saas-jamf",
    "saas-playwright",
    "saas-selenium",
    "saas-langchain",
    "saas-n8n",
    "saas-temporal",
    "saas-ros2",
    "saas-opcua",
    "saas-mqtt",
    "saas-vanta",
    "saas-drata",
    "saas-onetrust",
    "saas-wandb",
    "saas-mlflow",
    "saas-jupyter",
    "saas-ro-crate",
    "saas-epic",
    "saas-hl7v2",
    "saas-kafka",
    "saas-redis",
    "saas-oracle",
    "saas-cloudflare",
    "saas-hetzner",
    "saas-ovhcloud",
    "saas-elastic",
    "saas-new-relic",
    "saas-dynatrace",
    "saas-sumo-logic",
    "saas-wazuh",
    "saas-microsoft-sentinel",
    "saas-circleci",
    "saas-buildkite",
    "saas-bitbucket",
    "saas-tekton",
    "saas-pulumi",
    "saas-ansible",
    "saas-cloudformation",
    "saas-crossplane",
    "saas-helm",
    "saas-istio",
    "saas-cilium",
    "saas-rancher",
    "saas-mysql",
    "saas-clickhouse",
    "saas-duckdb",
    "saas-pgvector",
    "saas-pinecone",
    "saas-rabbitmq",
    "saas-nats",
    "saas-paypal",
    "saas-wise",
    "saas-plaid",
    "saas-coinbase",
    "saas-razorpay",
    "saas-mollie",
    "saas-bamboohr",
    "saas-greenhouse",
    "saas-rippling",
    "saas-deel",
    "saas-zendesk",
    "saas-freshdesk",
    "saas-intercom",
    "saas-zoho",
    "saas-pipedrive",
    "saas-sap",
    "saas-oracle-fusion",
    "saas-coupa",
    "saas-ariba",
    "saas-ramp",
    "saas-brex",
    "saas-crewai",
    "saas-autogen",
    "saas-openai-agents-sdk",
    "saas-claude-agent-sdk",
    "saas-semantic-kernel",
    "saas-zapier",
    "saas-make",
    "saas-secureframe",
    "saas-auditboard",
    "saas-oracle-health",
    "saas-meditech",
    "saas-dicom",
    "saas-smart-on-fhir",
    "saas-redox",
    "saas-zenodo",
    "saas-arxiv",
    "saas-orcid",
    "saas-datacite",
    "saas-osf",
    "saas-kaggle",
    "saas-huggingface",
    "saas-isaac",
    "saas-ur",
    "saas-fanuc",
    "saas-kuka",
    "saas-abb",
    "saas-siemens",
    "saas-modbus",
    "saas-crowdstrike",
    "saas-sentinelone",
    "saas-defender",
    "saas-puppeteer",
    "saas-appium",
    "saas-redshift",
    "saas-fivetran",
    "saas-dbt",
    "saas-airflow",
    "saas-dagster",
    "saas-prefect",
    "saas-anthropic",
    "saas-google-gemini",
    "saas-deepseek",
    "saas-mistral",
    "saas-cohere",
    "saas-xai",
    "saas-perplexity",
    "saas-moonshot-kimi",
    "saas-z-ai-glm",
    "saas-groq",
    "saas-cerebras",
    "saas-together-ai",
    "saas-fireworks-ai",
    "saas-openrouter",
    "saas-deepinfra",
    "saas-nvidia-nim",
    "saas-llama-cpp",
    "saas-vast-ai",
    "saas-vercel",
    "saas-supabase",
    "saas-posthog",
    "saas-resend",
    "saas-gmail",
    "saas-microsoft-graph",
    "saas-google-drive",
    "saas-sqlite",
    "saas-exa",
    "saas-renovate",
    "saas-dependabot",
    "saas-npm",
}
EXPECTED_MCP_DIRS = {"abundance-mcp", "dirgha-mcp", "lokahi"}
FORBIDDEN_SKILL_KEYS = {"version", "platforms", "triggers"}
SKILL_DESCRIPTION_MAX = 500
SVG_NS = "{http://www.w3.org/2000/svg}"
NAME_RE = re.compile(r"^[a-zA-Z0-9.-]+/[a-zA-Z0-9._-]+$")
ABS_PATH_RE = re.compile(r"\b[A-Za-z]:\\[A-Za-z]|/Users/[A-Za-z]+/|/home/[A-Za-z]+/")
SECRET_RE = re.compile(
    r"ghp_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}"
    r"|-----BEGIN [A-Z ]*PRIVATE KEY"
    r"|(api[_-]?key|password|secret|token)\s*[:=]\s*[\"'][^\"']{8,}[\"']",
    re.IGNORECASE,
)
CLAIM_RE = re.compile(r"(?i:\b(?:daemon|gateway|webhook|server-sent)\b)|\bACP\b")
ALLOWED_COMMANDS = {"npm", "dirgha", "git", "cd", "rm", "node"}
ONE_LINER = (
    "Dirgha is security, control and payment infrastructure "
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


def skip_ok(label):
    global checks
    checks += 1
    print(f"ok: {label}")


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


def front_matter_body(text):
    text = text.replace("\r\n", "\n")
    if not text.startswith("---\n"):
        return text
    end = text.find("\n---\n", 4)
    return text[end + 5:] if end != -1 else ""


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
        text = skill_md.read_text(encoding="utf-8", errors="replace")
        fields = parse_front_matter(text)
        check(fields is not None, f"skills/{name}/SKILL.md front matter delimiters parse")
        if fields is not None:
            check(fields.get("name") == name, f"skills/{name}/SKILL.md name == directory")
            description = fields.get("description", "")
            check(bool(description), f"skills/{name}/SKILL.md description present")
            check(description.startswith("Use when "),
                  f"skills/{name}/SKILL.md description starts with Use when")
            check(len(description) <= SKILL_DESCRIPTION_MAX,
                  f"skills/{name}/SKILL.md description <= {SKILL_DESCRIPTION_MAX} chars")
            keys = set(fields)
            if name == "multi-agent-coordinator":
                got = ", ".join(sorted(keys)) or "none"
                check(keys == {"name", "description"},
                      f"skills/{name}/SKILL.md frontmatter keys exactly [name, description] (got: {got})")
                body = front_matter_body(text)
                found = sorted({m.group(0) for m in CLAIM_RE.finditer(body)})
                shown = ", ".join(found) if found else "none"
                check(not found,
                      f"skills/{name}/SKILL.md body claims no daemon/gateway/webhook/server-sent/ACP "
                      f"(found: {shown})")
            else:
                forbidden = sorted(keys & FORBIDDEN_SKILL_KEYS)
                shown = ", ".join(forbidden) if forbidden else "none"
                check(not forbidden,
                      f"skills/{name}/SKILL.md frontmatter has none of version/platforms/triggers "
                      f"(found: {shown})")
        if name.startswith("saas-"):
            body = front_matter_body(text)
            for heading in ("## When to use", "## Preconditions", "## Commands",
                            "### CLI", "### API", "## Safety rules", "## Dirgha here"):
                check(heading in body,
                      f"skills/{name}/SKILL.md body has section: {heading}")
            hook = body.split("## Dirgha here", 1)[-1] if "## Dirgha here" in body else ""
            check("Dirgha" in hook,
                  f"skills/{name}/SKILL.md names the Dirgha hook")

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
    skill_count = len(EXPECTED_SKILLS)
    check(ONE_LINER in readme_text, "README carries the canonical category line")
    check("Status: **published** at https://github.com/Dirgha-AI/dirgha-skills" in readme_text,
          "README carries published status line for the repo URL")
    check(f"This repository holds {skill_count} of them" in readme_text,
          f"README states the skill count ({skill_count})")
    check(f"Published, at {skill_count} skills." in readme_text,
          f"README status line states the skill count ({skill_count})")
    check(f"{skill_count} agent skills" in readme_text,
          f"README banner alt text states the skill count ({skill_count})")
    for snippet in [
        "npx skills add Dirgha-AI/dirgha-skills --skill multi-agent-coordinator -a <host>",
        "docs/saas-skills-index.md",
        "agentskills.io/specification.md",
        "github.com/Dirgha-AI/dirgha",
        "dirgha.ai",
        "hello@dirgha.ai",
        "Apache-2.0 / MIT",
    ]:
        check(snippet in readme_text, f"README contains: {snippet}")
    check("## SaaS skills library" in readme_text,
          "README has a SaaS skills library section")
    check("## Install" in readme_text, "README has an Install section")
    check("## Status and scope" in readme_text, "README has a Status and scope section")
    # Presentation gate (added 2026-12-06 after the basic-README incident):
    # structure checks above cannot see design. These machine proxies are the
    # minimum a public front door must satisfy before a human visual pass.
    banner = root / "assets" / "banner.svg"
    check(banner.is_file() and banner.stat().st_size > 1000,
          "presentation: banner asset exists and is non-trivial")
    first_lines = "\n".join(readme_text.splitlines()[:6])
    check("assets/banner.svg" in first_lines,
          "presentation: README opens with the banner image")
    install_lines = [i for i, ln in enumerate(readme_text.splitlines(), 1)
                     if "npx skills add Dirgha-AI/dirgha-skills --skill multi-agent-coordinator" in ln]
    check(bool(install_lines) and install_lines[0] <= 60,
          "presentation: install command lands in the first screen (line <= 60)")
    check(not any(tok in readme_text for tok in ("TODO", "TBD", "Lorem ipsum")),
          "presentation: README carries no placeholder markers")
    for svg_name in ("how-it-works.svg", "skills-map.svg"):
        check((root / "assets" / svg_name).is_file(),
              f"presentation: {svg_name} asset exists")
    check("assets/skills-map.svg" in readme_text,
          "presentation: README embeds the skills map diagram")

    # SaaS skills index
    saas_index = root / "docs" / "saas-skills-index.md"
    saas_index_text = saas_index.read_text(encoding="utf-8", errors="replace") if saas_index.is_file() else ""
    check(saas_index.is_file(), "docs/saas-skills-index.md exists")
    for heading in ("## Categories", "## Inclusion criteria", "## Skills"):
        check(heading in saas_index_text,
              f"docs/saas-skills-index.md has section: {heading}")
    for name in sorted(n for n in EXPECTED_SKILLS if n.startswith("saas-")):
        check(f"`{name}`" in saas_index_text and f"../skills/{name}/SKILL.md" in saas_index_text,
              f"docs/saas-skills-index.md lists {name} with a link")

    image_tags = re.findall(r"<img\b[^>]*>", readme_text)
    for index, tag in enumerate(image_tags, 1):
        alt = re.search(r'\balt="([^"]*)"', tag)
        check(bool(alt and alt.group(1).strip()),
              f"presentation: README image {index} has non-empty alt text")

    for svg_name in ("banner.svg", "how-it-works.svg", "skills-map.svg"):
        svg_path = root / "assets" / svg_name
        label = f"assets/{svg_name}"
        if not svg_path.is_file():
            check(False, f"presentation: {label} exists")
            continue
        try:
            svg_root = ET.parse(svg_path).getroot()
        except ET.ParseError as exc:
            check(False, f"presentation: {label} parses as XML ({exc})")
            continue
        check(True, f"presentation: {label} parses as XML")
        check(svg_root.attrib.get("role") == "img", f"presentation: {label} has role=img")
        title = svg_root.find(f"{SVG_NS}title")
        desc = svg_root.find(f"{SVG_NS}desc")
        check(title is not None and bool((title.text or "").strip()),
              f"presentation: {label} has an accessible title")
        check(desc is not None and bool((desc.text or "").strip()),
              f"presentation: {label} has an accessible description")
        labelledby = svg_root.attrib.get("aria-labelledby", "").split()
        check(bool(labelledby) and title is not None and desc is not None
              and title.attrib.get("id") in labelledby and desc.attrib.get("id") in labelledby,
              f"presentation: {label} aria-labelledby references title and description")
        svg_text = svg_path.read_text(encoding="utf-8", errors="replace")
        check("#f4efe4" in svg_text, f"presentation: {label} uses the Dirgha paper token")
        check("#963d2b" in svg_text, f"presentation: {label} uses the Dirgha terracotta accent")
        check("#1840ed" not in svg_text and "#22c55e" not in svg_text,
              f"presentation: {label} carries no legacy blue/green badge colours")
        check("linearGradient" not in svg_text,
              f"presentation: {label} uses flat fills, not gradients")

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

    # Published repo remote: origin must exist. A .git-less export has no remotes
    # to inspect, so it is an explicit counted skip, never a silent drop.
    if (root / ".git").exists():
        out = subprocess.run(["git", "-C", str(root), "remote", "-v"], capture_output=True, text=True)
        remotes = {line.split()[0] for line in out.stdout.splitlines() if line.strip()}
        check(out.returncode == 0 and "origin" in remotes,
              "git origin remote configured (published repo)")
    else:
        skip_ok("git origin remote check skipped: no .git directory in scaffold copy (nothing to inspect)")

    print(f"RESULT: {'FAIL' if failures else 'PASS'} ({checks} checks, {len(failures)} failures)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
