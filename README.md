# In Vitro Experiment Planning

Generate lab planning sheets (CSV) for in vitro rumen fermentation experiments. Describe what you want to test — Claude Code helps design the experiment and generates YAML configs, CSV lab sheets, and SciSpot LIMS files.

## Quick Start

```bash
git clone https://github.com/dneef-ai/in-vitro-planning.git "In vitro Planning"
cd "In vitro Planning"
python3 -m venv .venv && source .venv/bin/activate
pip install pyyaml
```

Then open the folder in Claude Code and type `/project:plan-experiment` to design an experiment.

## First-Time Setup

See [SETUP.md](SETUP.md) for a detailed walkthrough — paste it into a Claude Code session and it will guide you through everything.

## How It Works

1. You describe what molecules and concentrations you want to test
2. Claude helps design the treatment list, stock preparations, and controls
3. YAML config files are generated for each fermentation system
4. `generate.py` converts YAML → CSV lab sheets + SciSpot import files

```bash
python3 generate.py 19-03-2026/190326_system1.yaml 19-03-2026/190326_system2.yaml
```

## Folder Structure

```
In vitro Planning/
├── compounds.yaml          # Shared compound library (MW, solvents, CAS numbers)
├── calculator.py           # Stock concentration calculations
├── config_loader.py        # YAML config loading + validation
├── csv_writer.py           # Lab sheet CSV generation
├── scispot_writer.py       # SciSpot LIMS CSV generation
├── generate.py             # CLI entry point
├── DD-MM-YYYY/             # Experiment folders (one per week)
│   ├── DDMMYY_system1.yaml # Experiment config
│   ├── *.csv               # Generated lab sheets
│   └── *_scispot_*.csv     # Generated SciSpot files
└── docs/plans/             # Experiment design documents
```
