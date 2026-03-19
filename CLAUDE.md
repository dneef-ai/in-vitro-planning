# In Vitro Experiment Planning

## Project Purpose
This tool generates lab planning sheets (CSV) for in vitro rumen fermentation experiments. The user describes what they want to test this week; you help design the experiment, then generate YAML config files and CSV lab sheets.

## How to Start Every Session
When the user opens this project, immediately:
1. Read `docs/plans/` for the most recent design doc to understand what was last run
2. Ask what experiment they want to set up — they will describe compounds, doses, and systems
3. Use the **brainstorming skill** to work through the design (bottle counts, doses, stock prep, vehicle equalization) before writing any files
4. Once the design is approved, generate: a dated subfolder, YAML configs, and CSV files
5. At end of session, ask the user for the path to their daily/weekly log and update it

## Project Folder Structure
All files are organised into dated subfolders (`DD-MM-YYYY/`). Root contains only source code and config:
- `calculator.py`, `config_loader.py`, `csv_writer.py`, `generate.py` — source code
- `compounds.yaml`, `CLAUDE.md`, `.gitignore` — config
- `docs/plans/` — design documents

## Generating Files
```bash
python3 generate.py <config.yaml>
# CSV is written to the same folder as the YAML
```
Each experiment goes in its own subfolder: `DD-MM-YYYY/`
- YAML files: `DDMMYY_system1.yaml`, `DDMMYY_system2.yaml`
- CSVs: auto-generated with `output_name` from YAML

## Compound Library
`compounds.yaml` — shared library of MW and stock defaults. Add new compounds here when first used. Key entries:
- **AB01** — methane inhibitor, pre-existing stock 1 mg/ml; full dose = 60 µl, half = 30 µl
- **AB02** — pyromellitic diimide, prepared in DMSO; standard dose 4 mg/L, 60 µl aliquot, 5 mL stock (20 mg in 5 mL DMSO)
- **Rhein** — MW 284.22, prepared in 0.1N NaOH; max solubility ~10 mg/mL; use serial dilution from master stock

## Rhein Stock Preparation (Serial Dilution)
Weigh once into a master stock, dilute to working stocks — avoids multiple weighings.
- Minimum aliquot volume to stay within 10 mg/mL solubility at 125 µM: **250 µl**
- Master: weigh X mg into Y mL 0.1N NaOH → 10 mg/mL; dilute portions to each working stock concentration
- Working stock mass formula: `target_µM × (284.22/1000) × (bottle_mL / aliquot_µL) × stock_mL`
- Example (Feb 23): 70 mg master in 7 mL → 5 working stocks at 25/50/75/100/125 µM

## Vehicle Equalization
Always equalize solvents across all bottles in a system:
- **NaOH systems**: add plain 0.1N NaOH (same volume as Rhein aliquot) to all non-Rhein bottles
- **DMSO systems**: add plain DMSO (60 µl) to all non-AB02 bottles

## DMSO Volume Limit
**Maximum 60 µL DMSO (or DMSO-dissolved compound) per bottle.** DMSO is biologically active at higher volumes — it caused ~18% CH4 decrease on its own at 120 µL (Feb 2). When designing stock concentrations for DMSO-soluble compounds, always ensure the aliquot volume stays ≤ 60 µL. If an existing stock is too dilute to deliver the target dose in 60 µL, accept the lower achievable dose rather than exceeding the DMSO limit.

## CSV Format
`Bottle, Sample, [pre-existing cols], Additive 1, (stock prep), Additive 2, (stock prep), (empty)`
- Pre-existing compounds (type: pre_existing) get their own named column
- Stock prep shown on first replicate row only; blank on second
- `stock_prep_note` field in YAML overrides auto-calculated stock prep text

## Experiment History (recent)
- **2026-02-09**: AB02 at 0.9 and 4 mg/L; quinone screening with AB01 half-dose
- **2026-02-16**: Rhein 25/50/75 µM ± AB01 half/full; best result: Rhein 75 µM + AB01 full (-4.7% vs TMR)
- **2026-02-23**: Rhein 25–125 µM ± AB01 (System 1, 26 bottles); Rhein 25–100 µM ± AB02 (System 2, 18 bottles)

## Key Scientific Context
- **AB01** suppresses methane 87–100% but causes VFA deficit (-3% to -35% depending on inoculum)
- **Rhein** acts as extracellular electron shuttle; dose-linear propionate increase; performs better at higher doses with full AB01
- **AB02** (pyromellitic diimide): 4 mg/L ≈ 10 mg/kg DM in vivo; ~27% VFA suppression, different mechanism from AB01 (less H2 accumulation)
- Analysis reports live in `/Users/danielneef/Projects/Fermentation-Analysis/reports/`
