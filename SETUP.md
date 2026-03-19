# First-Time Setup Guide

## Before You Start (do this part yourself)

You need to do these steps manually before Claude Code can help with the rest.

### 1. Install Claude Code

Claude Code is a command-line AI assistant. You need a Claude Pro, Team, or Max subscription to use it (ask Daniel if you don't have one).

Open **Terminal** (find it in Applications → Utilities, or search Spotlight for "Terminal") and run:

```bash
# Install Homebrew (macOS package manager) if you don't have it
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install Node.js (required by Claude Code)
brew install node

# Install Claude Code
npm install -g @anthropic-ai/claude-code
```

### 2. Launch Claude Code

In Terminal, type:
```bash
claude
```

The first time, it will ask you to log in with your Anthropic/Claude account. Follow the prompts.

### 3. Paste the rest of this file

Once Claude Code is running, copy everything below the line and paste it in. Claude will walk you through the remaining setup.

---

Claude, you are helping a new user set up this project on their machine. Walk through each step below. Before each step, check if it's already done and skip if so. Be friendly and explain what you're doing.

## Step 1: Create a Projects Folder

Check if `~/Projects` exists. If not, create it:
```bash
mkdir -p ~/Projects
```
This keeps all code projects organised in one place.

## Step 2: Install Prerequisites

### Python 3
Check: `python3 --version`
- If missing, install: `brew install python3` (macOS)
- Need version 3.8 or higher

### Git
Check: `git --version`
- Should already be installed on macOS. If not: `xcode-select --install`

### GitHub CLI (for pushing experiment files)
Check: `gh --version`
- If missing: `brew install gh`
- Then authenticate: `gh auth login` — follow the browser prompts to log in with GitHub
- This is needed so Madeleine can push her experiment plans to the shared repo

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
pip install -r requirements.txt
```

## Step 5: Verify Everything Works

Run the generator on an existing experiment config to make sure it works:
```bash
cd ~/Projects/In\ vitro\ Planning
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

> **Setup complete!** To plan your next experiment, open this project folder in Claude Code:
>
> ```bash
> cd ~/Projects/In\ vitro\ Planning
> claude
> ```
>
> Then type `/project:plan-experiment` to design an experiment.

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
