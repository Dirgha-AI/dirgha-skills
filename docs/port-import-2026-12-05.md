# Port import, 2026-12-05

> Superseded in part, 2026-12-06: the descriptions were rewritten to start with
> "Use when" instead of appending trigger fragments. Bodies and evals remain
> byte-identical. The diffs below record the original 2026-12-05 import.

Milestone `O126 skills-port-import`. Executes the decision in
`mission-control/growth/laxmi-submissions-2026-12-05/SINGLE-SKILLS-REPO-DECISION.md`:
one public skills home, every skill flat under `skills/<frontmatter-name>/`.

Sources, read-only, at the pinned commits:

- Source clone `worktrees/startup-agent-skills`
  (MIT, `Copyright (c) 2026 Startup Skills contributors`): startup skills at
  remote `main` HEAD `7cbc184` and unchanged on branch tip `4ec0b25`;
  `vc-scouting-eval` at branch tip `4ec0b25`.
- Destination: `Dirgha-AI/dirgha-skills`, branch `mlai/skills-port-import`,
  base `7555e31`.

Every file below was read from git objects at `4ec0b25` with
`git show 4ec0b25:<path>`, written to the destination, and compared byte-for-byte.
For `SKILL.md` the comparison is per section: the frontmatter lines itemised below
changed, while everything from the closing `---` onward is byte-identical to the
source. Every other file is a full-file byte comparison.

## Pre-flight audit

Run on `dirgha-server` (`srv1215542`) against a clean `git archive` of `4ec0b25`:
`python3 audit_skills.py src-4ec0b25`.

| Skill | Frontmatter keys | name == dir | Description | Triggers | Missing from description | `disable-model-invocation` | evals | Other files |
|---|---|---|---|---|---|---|---|---|
| `post-eval` | name, description, triggers, disable-model-invocation | Y | 350 chars | 6 | `post feedback` | false | Y | evals/evals.json |
| `lean-startup-method` | name, description, triggers, disable-model-invocation | Y | 235 chars | 5 | `build measure learn` | false | Y | evals/evals.json |
| `aeo-geo-playbook` | name, description, triggers, disable-model-invocation | Y | 349 chars | 5 | `AEO playbook`, `GEO playbook`, `AI visibility audit` | false | Y | evals/evals.json |
| `growth-hacking-loop` | name, description, triggers, disable-model-invocation | Y | 259 chars | 5 | `user activation`, `retention loop` | false | Y | evals/evals.json |
| `traction-channel-prioritization` | name, description, triggers, disable-model-invocation | Y | 266 chars | 6 | `traction testing` | false | Y | evals/evals.json |
| `scaling-up-framework` | name, description, triggers, disable-model-invocation | Y | 234 chars | 6 | `scaling up`, `company scaling`, `one page strategic plan` | false | Y | evals/evals.json |
| `content-strategy-framework` | name, description, triggers, disable-model-invocation | Y | 247 chars | 6 | none | false | Y | evals/evals.json |
| `doing-content-right-sop` | name, description, triggers, disable-model-invocation | Y | 261 chars | 6 | none | false | Y | evals/evals.json |
| `acquisition-readiness-audit` | name, description, triggers, disable-model-invocation | Y | 304 chars | 7 | none | false | Y | evals/evals.json |
| `ai-native-build-log` | name, description, triggers, disable-model-invocation | Y | 280 chars | 6 | `how I built with AI` | false | Y | evals/evals.json |
| `deep-work-protocol` | name, description, triggers, disable-model-invocation | Y | 226 chars | 6 | none | false | Y | evals/evals.json |
| `unicorn-pattern-analysis` | name, description, triggers, disable-model-invocation | Y | 276 chars | 6 | none | false | Y | evals/evals.json |
| `business-plan-template` | name, description, triggers, disable-model-invocation | Y | 278 chars | 7 | `winning business plan` | false | Y | evals/evals.json |
| `category-positioning-sop` | name, description, triggers, disable-model-invocation | Y | 256 chars | 5 | `AI wrapper to category leader` | false | Y | evals/evals.json |

Name mismatches: none. `version` or `platforms` keys: none. All 14 carry
`evals/evals.json` and no `references/`, `scripts/`, or `assets/` subdirectories.

Clone validator baseline on the pristine tree:

```text
$ ssh dirgha-server 'cd .../src-4ec0b25 && python3 tools/validate_skills.py; echo "validator exit=$?"'
All 14 skills valid. README table matches skills/.
validator exit=0
```

## Itemisation

| Skill | Source | Destination | Triggers folded into description | Byte-identical files | evals |
|---|---|---|---|---|---|
| `post-eval` | `skills/00-post-eval/post-eval/` | `skills/post-eval/` | `post feedback` | 1 | Y |
| `lean-startup-method` | `skills/01-startup-strategy/lean-startup-method/` | `skills/lean-startup-method/` | `build measure learn` | 1 | Y |
| `aeo-geo-playbook` | `skills/02-growth-traction/aeo-geo-playbook/` | `skills/aeo-geo-playbook/` | `AEO playbook`, `GEO playbook`, `AI visibility audit` | 1 | Y |
| `growth-hacking-loop` | `skills/02-growth-traction/growth-hacking-loop/` | `skills/growth-hacking-loop/` | `user activation`, `retention loop` | 1 | Y |
| `traction-channel-prioritization` | `skills/02-growth-traction/traction-channel-prioritization/` | `skills/traction-channel-prioritization/` | `traction testing` | 1 | Y |
| `scaling-up-framework` | `skills/03-scaling-leadership/scaling-up-framework/` | `skills/scaling-up-framework/` | `scaling up`, `company scaling`, `one page strategic plan` | 1 | Y |
| `content-strategy-framework` | `skills/04-content-marketing/content-strategy-framework/` | `skills/content-strategy-framework/` | none | 1 | Y |
| `doing-content-right-sop` | `skills/04-content-marketing/doing-content-right-sop/` | `skills/doing-content-right-sop/` | none | 1 | Y |
| `acquisition-readiness-audit` | `skills/05-exit-acquisition/acquisition-readiness-audit/` | `skills/acquisition-readiness-audit/` | none | 1 | Y |
| `ai-native-build-log` | `skills/06-productivity-thinking/ai-native-build-log/` | `skills/ai-native-build-log/` | `how I built with AI` | 1 | Y |
| `deep-work-protocol` | `skills/06-productivity-thinking/deep-work-protocol/` | `skills/deep-work-protocol/` | none | 1 | Y |
| `unicorn-pattern-analysis` | `skills/07-case-studies/unicorn-pattern-analysis/` | `skills/unicorn-pattern-analysis/` | none | 1 | Y |
| `business-plan-template` | `skills/08-planning-process/business-plan-template/` | `skills/business-plan-template/` | `winning business plan` | 1 | Y |
| `category-positioning-sop` | `skills/08-planning-process/category-positioning-sop/` | `skills/category-positioning-sop/` | `AI wrapper to category leader` | 1 | Y |
| `vc-scouting-eval` | `skills/vc-scouting-eval/` | `skills/vc-scouting-eval/` | none | 18 | Y |

`files_identical` counts files other than `SKILL.md`: the startups each ship
`evals/evals.json`; `vc-scouting-eval` ships its full tree (18 tracked files).

### Exact frontmatter lines changed

`post-eval`

```diff
- description: Evaluate a draft social post (X/Twitter or LinkedIn) before publishing. Scores strategic alignment, proof of work, content quality, timing, and risk, then recommends POST or DON'T POST. Use when the user says "evaluate this post", "should I post this", "review my tweet", "check this LinkedIn", "is this post good", or pastes draft copy for feedback.
+ description: Evaluate a draft social post (X/Twitter or LinkedIn) before publishing. Scores strategic alignment, proof of work, content quality, timing, and risk, then recommends POST or DON'T POST. Use when the user says "evaluate this post", "should I post this", "review my tweet", "check this LinkedIn", "is this post good", or pastes draft copy for feedback, post feedback.
- triggers (6 entries) removed
```

`lean-startup-method`

```diff
- description: Apply the Build-Measure-Learn feedback loop to validate business hypotheses with minimum viable products. Use when the user asks about lean startup, MVP design, validated learning, build-measure-learn, or whether to pivot or persevere.
+ description: Apply the Build-Measure-Learn feedback loop to validate business hypotheses with minimum viable products. Use when the user asks about lean startup, MVP design, validated learning, build-measure-learn, or whether to pivot or persevere, build measure learn.
- triggers (5 entries) removed
```

`aeo-geo-playbook`

```diff
- description: Answer Engine Optimization / Generative Engine Optimization playbook. A repeatable system for becoming the answer AI engines give for your category queries. Use when the user mentions AEO, GEO, AI visibility, answer engine optimization, generative engine optimization, or getting cited by ChatGPT, Claude, Perplexity, Gemini, or Google AI Overviews.
+ description: Answer Engine Optimization / Generative Engine Optimization playbook. A repeatable system for becoming the answer AI engines give for your category queries. Use when the user mentions AEO, GEO, AI visibility, answer engine optimization, generative engine optimization, or getting cited by ChatGPT, Claude, Perplexity, Gemini, or Google AI Overviews, AEO playbook, GEO playbook, AI visibility audit.
- triggers (5 entries) removed
```

`growth-hacking-loop`

```diff
- description: Run rapid growth experiments across acquisition, activation, retention, and revenue using a structured growth team process. Use when the user mentions growth hacking, growth teams, rapid experimentation, activation, retention, or a stalled acquisition funnel.
+ description: Run rapid growth experiments across acquisition, activation, retention, and revenue using a structured growth team process. Use when the user mentions growth hacking, growth teams, rapid experimentation, activation, retention, or a stalled acquisition funnel, user activation, retention loop.
- triggers (5 entries) removed
```

`traction-channel-prioritization`

```diff
- description: Systematically identify and test your highest-potential traction channels using the bullseye framework. Use when the user asks which traction channel to test, mentions the bullseye framework, customer acquisition, channel prioritization, or the 19 traction channels.
+ description: Systematically identify and test your highest-potential traction channels using the bullseye framework. Use when the user asks which traction channel to test, mentions the bullseye framework, customer acquisition, channel prioritization, or the 19 traction channels, traction testing.
- triggers (6 entries) removed
```

`scaling-up-framework`

```diff
- description: Align People, Strategy, Execution, and Cash to scale a company past the founder-led stage. Use when the user asks about scaling a company, organizational alignment, Rockefeller habits, a one-page strategic plan, or growth bottlenecks.
+ description: Align People, Strategy, Execution, and Cash to scale a company past the founder-led stage. Use when the user asks about scaling a company, organizational alignment, Rockefeller habits, a one-page strategic plan, or growth bottlenecks, scaling up, company scaling, one page strategic plan.
- triggers (6 entries) removed
```

`content-strategy-framework`

```diff
- triggers (6 entries) removed
```

`doing-content-right-sop`

```diff
- triggers (6 entries) removed
```

`acquisition-readiness-audit`

```diff
- triggers (7 entries) removed
```

`ai-native-build-log`

```diff
- description: Document and demonstrate how to build software with AI-native workflows — prompting, agent orchestration, build process, and the result. Use when the user mentions an AI-native build, building with AI, an AI-native workflow, prompting process, agent orchestration, or a build log.
+ description: Document and demonstrate how to build software with AI-native workflows — prompting, agent orchestration, build process, and the result. Use when the user mentions an AI-native build, building with AI, an AI-native workflow, prompting process, agent orchestration, or a build log, how I built with AI.
- triggers (6 entries) removed
```

`deep-work-protocol`

```diff
- triggers (6 entries) removed
```

`unicorn-pattern-analysis`

```diff
- triggers (6 entries) removed
```

`business-plan-template`

```diff
- description: Write a comprehensive business plan with executive summary, market analysis, competitive positioning, and financial projections. Use when the user asks for a business plan, financial projections, market analysis, a funding ask, competitive analysis, or a business plan template.
+ description: Write a comprehensive business plan with executive summary, market analysis, competitive positioning, and financial projections. Use when the user asks for a business plan, financial projections, market analysis, a funding ask, competitive analysis, or a business plan template, winning business plan.
- triggers (7 entries) removed
```

`category-positioning-sop`

```diff
- description: How to turn a thin AI wrapper startup into a category leader. Positioning SOP for AI-native startups. Use when the user mentions category positioning, turning an AI wrapper into a category leader, a positioning SOP, category design, or startup positioning.
+ description: How to turn a thin AI wrapper startup into a category leader. Positioning SOP for AI-native startups. Use when the user mentions category positioning, turning an AI wrapper into a category leader, a positioning SOP, category design, or startup positioning, AI wrapper to category leader.
- triggers (5 entries) removed
```

`vc-scouting-eval`

```diff
(no changes: frontmatter already exactly name + description)
```

`vc-scouting-eval` was copied byte-identically with zero edits. Hash proof:

```text
see the Verification section: every tracked file compares equal on the server
```

## Final tree

19 flat skill directories under `skills/`:

```text
skills/acquisition-readiness-audit/
skills/aeo-geo-playbook/
skills/ai-native-build-log/
skills/business-plan-template/
skills/category-positioning-sop/
skills/content-strategy-framework/
skills/deep-work-protocol/
skills/deepseek-worker-briefing/
skills/doing-content-right-sop/
skills/growth-hacking-loop/
skills/lean-startup-method/
skills/multi-agent-coordinator/
skills/post-eval/
skills/scaling-up-framework/
skills/strict-diff-reviewer/
skills/traction-channel-prioritization/
skills/ui-ux-polish-audit/
skills/unicorn-pattern-analysis/
skills/vc-scouting-eval/
```

## Verification

All oracle commands ran on `dirgha-server` (`srv1215542`, Ubuntu, Python 3.12.3)
against a fresh `git archive` of the committed tree. Transcripts are in the
milestone report; the exact commands are:

```bash
python3 scripts/verify-scaffold.py
python3 -m unittest discover -s skills/vc-scouting-eval/tests
grep -rInE 'gmail|@dirgha|C:\\|/Users/' skills/  # expected: no hits
```
