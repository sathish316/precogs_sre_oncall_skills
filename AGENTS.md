# AGENTS.md

PreCogs is a set of AgentSkills for SRE and on-call work: investigating alerts and
incidents, and analysing metrics and logs. It is the companion of
`sathish316/codd_query_engine` (now called qmelt), which turns questions into PromQL and
LogQL queries. `README.md` has the overview and example prompts.

## Two skills folders

- `skills/` is the product: the skills people install from this repo. Work happens here.
- `.agents/skills/` holds development tools for agents working on this repo. They are not
  part of PreCogs, so don't put a PreCogs skill there.

## Layout

- `skills/metric_analyzer/`: finds relevant metrics, generates and runs PromQL, detects anomalies
- `skills/log_analyzer/`: generates and runs LogQL for an issue
- `skills/sre_and_oncall_companion/`: the end-to-end investigation, instructions only
- `mcp/` and `sandbox/`: MCP servers and sample systems, as git submodules
- `doc/`: how to use the skills from Claude Code, Codex and Cursor

## Working on a skill

- Each skill has a `SKILL.md`. The analyzers also have a `script/` folder with its own
  `pyproject.toml`; run its commands from there, for example
  `uv run orchestrate.py --help`.
- The analyzers reach Codd, Prometheus and Loki through the MCP servers in
  `script/mcp.json`. `script/mcp.sample.json` is the template.
- They need a running Codd service with its semantic index filled. `doc/` has the steps.
- `.claude/skills` is git-ignored here. `.agents/install-skills.sh` creates it, and keeps any
  skills of your own that are already in it.
- There are no automated tests yet.

## Branches

Day-to-day work goes to `develop`, not to `main`.

## Agent skills

Development skills live in `.agents/skills`, and the installer links them into
`.claude/skills` for Claude Code. `.agents/skills.yaml` lists them: the pstack skills
(start with `poteto-mode`, which picks the right workflow for a task), the `pdlc-*`
product development skills, and `ponytail-review` for reviewing a change before a PR.

The skills come from git repos pinned as submodules in `.agents/skills-repos`,
which `git clone --recurse-submodules` leaves out. After cloning, and after
editing `.agents/skills.yaml`, run `.agents/install-skills.sh`. Don't edit files
under `.agents/skills-repos`: change a source's `ref` in `.agents/skills.yaml`
instead. A skill made for this repo alone goes in `.agents/skills/<name>/SKILL.md`
as a normal folder. Skills that need per-repo settings (the `pdlc-*` skills) keep
them under `config:` in `.agents/skills.yaml`, which is committed.
