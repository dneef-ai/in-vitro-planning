# First-Time Setup Guide

**This file is meant to be pasted into a Claude Code session.** Claude will read these instructions and walk you through each step interactively.

---

Claude, you are helping a new user set up this project on their machine. Walk through each step below. Before each step, check if it's already done and skip if so. Be friendly and explain what you're doing.

## Step 1: Create a Projects Folder

Check if `~/Projects` exists. If not, create it:
```bash
mkdir -p ~/Projects
```
This keeps all code projects organised in one place.

## Step 2: Install Prerequisites

### Node.js (required for Claude Code)
Check: `node --version`
- If missing, install: `brew install node` (macOS) or download from nodejs.org
- Need version 18 or higher

### Python 3
Check: `python3 --version`
- If missing, install: `brew install python3` (macOS)
- Need version 3.8 or higher

### Git
Check: `git --version`
- Should already be installed on macOS. If not: `xcode-select --install`

## Step 3: Clone the Repository

```bash
cd ~/Projects
git clone https://github.com/dneef-ai/in-vitro-planning.git "In vitro Planning"
cd "In vitro Planning"
```

## Step 4: Set Up Python Environment

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install pyyaml
```

## Step 5: Verify Everything Works

Run the generator on an existing experiment config to make sure it works:
```bash
source .venv/bin/activate
python3 generate.py 16-03-2026/160326_system1.yaml
```

You should see output like:
```
Generated: .../16-03-2026/16-03-2026 AB04 Nitrogen Screen.csv
Generated: .../16-03-2026/16-03-2026_system1_scispot_compounds.csv
Generated: .../16-03-2026/16-03-2026_system1_scispot_bottles.csv
```

If this works, the core setup is complete!

## Step 6: Configure Git Identity

Set up git so commits are properly attributed:
```bash
git config user.name "Madeleine Hollander"
git config user.email "madeleine@agteria.com"
```

## Step 7: You're Ready!

Tell the user:

> **Setup complete!** To plan your next experiment, type:
>
> `/project:plan-experiment`
>
> This will walk you through choosing molecules, concentrations, and generating all the lab sheets.

---

## Optional: Install Superpowers Plugin

Superpowers enhances Claude Code with structured brainstorming and planning workflows. It's not required for experiment planning but improves the overall experience.

In Claude Code, run:
```
/install-plugin superpowers@claude-plugins-official
```

Claude Code will prompt you to confirm the installation. Say yes.

## Optional: Connect Airtable (Historical Experiment Lookups)

Connecting Airtable allows the experiment planner to look up what concentrations have been tested before and what results they gave. This is optional — the planner works without it using standard concentration guidelines.

### What You Need
1. An Airtable account with access to the Agteria experiment bases
2. An Airtable Personal Access Token (PAT):
   - Go to https://airtable.com/create/tokens
   - Create a new token with scopes: `data.records:read`, `data.records:write`, `schema.bases:read`
   - Grant access to the VFA and Gas Analysis bases

### Configure the MCP Server
Add this to your Claude Code settings. In Claude Code, you can ask:
"Please add the Airtable MCP server to my settings"

The key Airtable bases are:
- **VFA Analysis**: `appflDkmC1beAJRvO`
- **Gas Analysis**: `appSwI8b8IFXEVGUx`

Once connected, `/project:plan-experiment` will automatically search for previous results when suggesting concentrations.
