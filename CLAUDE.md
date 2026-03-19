# In Vitro Experiment Planning

## Welcome

When the user opens this project:

1. Pull the latest changes: `git pull origin main`
2. Activate the Python environment: `source .venv/bin/activate`
3. Greet them and offer:

> "Ready to plan an experiment? Type `/project:plan-experiment` to get started, or just tell me what you'd like to test this week."

If they describe an experiment directly (molecules, doses, etc.), follow the same flow as the plan-experiment command.

## What This Tool Does

This project generates lab planning sheets (CSV) and SciSpot LIMS files for in vitro rumen fermentation experiments. The user describes what they want to test; you help design the experiment (treatments, doses, stock prep, controls), then generate the files.

## Generating Files

```bash
source .venv/bin/activate
python3 generate.py <config1.yaml> [config2.yaml ...]
```

Each experiment goes in a dated subfolder: `DD-MM-YYYY/`
- YAML configs: `DDMMYY_system1.yaml`, `DDMMYY_system2.yaml`
- CSVs: auto-generated from `output_name` in YAML
- Always run `generate.py` with ALL configs for a date to get correct SciSpot output

## Compound Library

`compounds.yaml` contains all tested compounds with MW, solvents, CAS numbers, and SciSpot IDs. When the user mentions a new compound, add it here before generating configs.

Key compounds:
- **AB01** — methane inhibitor, pre-existing stock 1 mg/ml; full dose = 60 µl, half = 30 µl
- **AB02** — standard control molecule (as of Mar 2026). 4 mg/L in 60 µL DMSO from 5 mL stock (20 mg in 5 mL DMSO). ~27% VFA suppression. Use as default control in AB03/AB04 experiments.
- **Rhein** — MW 284.22, 0.1N NaOH solvent, max 10 mg/mL solubility. Use serial dilution from master stock.

## Rules You Must Follow

These are scientific constraints. Apply them silently when designing experiments — don't ask the user about them unless there's a conflict.

### DMSO Limit
**Maximum 60 µL DMSO (or DMSO-dissolved compound) per bottle.** DMSO is biologically active — at 120 µL it caused ~18% CH4 decrease on its own (Feb 2 experiment). Design stock concentrations so the aliquot stays ≤ 60 µL. If a dose can't be delivered in 60 µL, accept the lower achievable dose rather than exceeding 60 µL.

### Vehicle Equalization
When a system uses DMSO or NaOH for some treatments, add the same volume of plain solvent to control bottles so all bottles receive the same solvent background.
- DMSO systems: add 60 µL plain DMSO to TMR and other non-DMSO-compound bottles
- NaOH systems: add matched volume of 0.1N NaOH to non-treatment bottles

### Stock Preparation Rules
- Anything under 10 mg per bottle → make a stock solution
- Anything over 10 mg per bottle → weigh directly into bottle
- Water-soluble: standard 250–500 µL aliquot from 5 mL stock
- DMSO-soluble: 60 µL aliquot from 1–5 mL stock (concentration must be high enough to deliver dose in 60 µL)
- Serial dilution for dose-response: one master stock at max concentration, dilute to working stocks

### Bottle Limits
- Maximum 26 bottles per system (13 treatments × 2 replicates)
- System 2 can be smaller (e.g., 18 bottles = 9 treatments × 2 replicates)

## CSV Format
`Bottle, Sample, [pre-existing cols], Additive 1, (stock prep), Additive 2, (stock prep), (empty)`
- Pre-existing compounds (type: `pre_existing`) get their own named column
- Stock prep text shown on first replicate row only; blank on second replicate
- `stock_prep_note` field in YAML overrides auto-calculated stock prep text

## After Generating

Always commit and push experiment files to GitHub so the team can see them:
```bash
git add DD-MM-YYYY/
git add compounds.yaml  # if new compounds were added
git commit -m "experiment: DD-MM-YYYY [brief description]"
git push origin main
```

## Experiment History

- **Feb 9**: AB02 at 0.9 and 4 mg/L; quinone screening with AB01 half-dose
- **Feb 16**: Rhein 25/50/75 µM ± AB01 half/full; best: Rhein 75 µM + AB01 full (-4.7% vs TMR)
- **Feb 23**: Rhein 25–125 µM ± AB01 (System 1); Rhein 25–100 µM ± AB02 (System 2)
- **Mar 2**: AB03 Companion Screen (System 1, 26 bottles); AB04 Hit Screen (System 2, 18 bottles)
- **Mar 16**: AB04 Nitrogen Screen (System 1, 26 bottles); AB03 WLP Acetate Recovery (System 2, 18 bottles)

## Scientific Context

- **AB01** suppresses methane 87–100% but causes VFA deficit (-3% to -35% depending on inoculum)
- **Rhein** acts as extracellular electron shuttle; dose-linear propionate increase; works better at higher doses with full AB01
- **AB02** (pyromellitic diimide): 4 mg/L ≈ 10 mg/kg DM in vivo; ~27% VFA suppression, different mechanism from AB01 (less H₂ accumulation)
