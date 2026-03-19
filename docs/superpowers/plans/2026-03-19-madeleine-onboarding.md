# Madeleine Onboarding Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Enable Madeleine to independently plan in vitro experiments using Claude Code with a guided `/plan-experiment` workflow.

**Architecture:** Four files ship with the repo: SETUP.md (onboarding todo list), README.md (GitHub landing page), updated CLAUDE.md (lab-user instructions), and `.claude/commands/plan-experiment.md` (guided experiment planning slash command). The slash command lives in `.claude/commands/` so it's available immediately after clone — no plugin install required for the core workflow. Superpowers is included as optional-but-recommended for brainstorming quality.

**Tech Stack:** Claude Code, Python 3, pyyaml, git, superpowers plugin (optional), Airtable MCP (optional)

---

### Task 1: Create `.claude/commands/plan-experiment.md`

**Files:**
- Create: `.claude/commands/plan-experiment.md`

This is the core deliverable — the guided workflow Madeleine invokes with `/project:plan-experiment`.

- [ ] **Step 1: Create the commands directory**

```bash
mkdir -p "/Users/danielneef/Projects/In vitro Planning/.claude/commands"
```

- [ ] **Step 2: Write the plan-experiment command**

The command file is a prompt template that Claude follows when invoked. It must:

1. Ask which project (AB03/AB04/Other) and explain each briefly
2. Ask what molecules to test — fuzzy-match against `compounds.yaml`, offer to add new ones
3. Suggest concentrations using two sources:
   - **Airtable lookup** (if available): query Treatment Summary tables for prior results on these molecules
   - **Hard-coded rules** (always available):
     - DMSO-soluble: 10–50 µM typical, max 60 µL aliquot
     - Water-soluble: 0.5–10 mM typical, 250–500 µL aliquot from 5 mL stock
     - NaOH-soluble: follow Rhein serial dilution pattern
     - Flag anything exceeding DMSO 60 µL limit or solubility ceiling
   - Show what was tested before if Airtable is connected
4. Ask how many systems (1 or 2), max 26 bottles per system
5. Design treatment list: auto-include Blank (filtered RF), TMR, vehicle control, AB02 control
6. Present summary table for approval
7. Generate: dated folder (`DD-MM-YYYY/`), YAML configs, CSVs, SciSpot files
8. Offer to `git add`, commit, and push

Content: see Task 1 implementation below. Full file content will be written directly.

- [ ] **Step 3: Verify the command file is valid markdown with no syntax errors**

```bash
wc -l ".claude/commands/plan-experiment.md"
```

- [ ] **Step 4: Commit**

```bash
git add .claude/commands/plan-experiment.md
git commit -m "feat: add /plan-experiment guided workflow command"
```

---

### Task 2: Create `SETUP.md`

**Files:**
- Create: `SETUP.md`

The onboarding guide Madeleine pastes into her first Claude Code session. Must be written as instructions TO CLAUDE, not to Madeleine — Claude reads it and walks her through each step.

Flow:
1. Create project folder: `mkdir -p ~/Projects` (or ask where she wants it)
2. Check/install Node.js (required for Claude Code)
3. Install Claude Code: `npm install -g @anthropic-ai/claude-code`
4. Clone the repo into `~/Projects/`
5. `cd` into repo, create Python venv, install pyyaml
6. Verify: run `python3 generate.py` on an existing YAML to confirm output
7. **(Optional)** Install superpowers plugin: `/install-plugin superpowers@claude-plugins-official`
8. **(Optional)** Set up Airtable MCP for historical experiment lookups
   - Airtable base IDs: VFA `appflDkmC1beAJRvO`, Gas `appSwI8b8IFXEVGUx`
   - Needs API key from Airtable account
9. Done — point to `/project:plan-experiment`

Each step should have a "skip if already done" check.

- [ ] **Step 1: Write SETUP.md**

Full file content will be written directly.

- [ ] **Step 2: Commit**

```bash
git add SETUP.md
git commit -m "feat: add onboarding setup guide for new users"
```

---

### Task 3: Update `CLAUDE.md`

**Files:**
- Modify: `CLAUDE.md`

Rewrite for a lab scientist audience:
- Greeting: "Welcome! Type `/project:plan-experiment` to design this week's experiment."
- Keep all scientific rules (DMSO limits, vehicle equalization, stock prep conventions) but frame them as rules Claude follows silently, not developer docs
- Remove references to brainstorming skill (that's Daniel's workflow; Madeleine's is the slash command)
- Keep compound library docs, experiment history, CSV format docs
- Add section on how to add new compounds
- Remove analysis reports path (that's Daniel-specific)

- [ ] **Step 1: Rewrite CLAUDE.md**

Full replacement content will be written directly.

- [ ] **Step 2: Commit**

```bash
git add CLAUDE.md
git commit -m "feat: rewrite CLAUDE.md for lab-user audience"
```

---

### Task 4: Create `README.md`

**Files:**
- Create: `README.md`

Short GitHub-facing readme:
- What this project does (1 paragraph)
- Quick start (clone, setup, run)
- Link to SETUP.md for detailed first-time setup
- Link to `/project:plan-experiment` for experiment planning
- Brief description of folder structure

- [ ] **Step 1: Write README.md**

Full file content will be written directly.

- [ ] **Step 2: Commit**

```bash
git add README.md
git commit -m "feat: add README for GitHub"
```

---

### Task 5: Push all changes

- [ ] **Step 1: Push to GitHub**

```bash
git push origin main
```

- [ ] **Step 2: Verify repo is accessible**

```bash
gh repo view dneef-ai/in-vitro-planning --web
```
