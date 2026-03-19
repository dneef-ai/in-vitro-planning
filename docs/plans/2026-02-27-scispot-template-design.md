# SciSpot Template Integration Design

**Date:** 2026-02-27

## Purpose

Adjust the CSV generator to produce SciSpot-compatible output alongside the existing lab planning CSV. SciSpot requires two separate sheets (uploaded as CSVs): a Compounds sheet for stock preparation details, and a Bottle set up sheet with one row per compound per bottle (long format).

## Output Files

Running `python3 generate.py <config.yaml>` will produce three files:

1. **Old CSV** (unchanged) — e.g. `23-02-2026 Rhein.csv`
2. **SciSpot Compounds CSV** — e.g. `23-02-2026 Rhein_compounds.csv`
3. **SciSpot Bottle set up CSV** — e.g. `23-02-2026 Rhein_bottles.csv`

## Compounds CSV

Headers: `Cas number | Amount mg | Solvent amount mL | Target Conc (in rumen fluid)`

- One row per compound-at-dose (e.g. Rhein 25 µM and Rhein 50 µM are separate rows)
- CAS numbers from `compounds.yaml`
- Pre-existing compounds (e.g. AB01): Amount mg and Solvent amount mL left blank, Target Conc shows stock concentration
- Stock-prepared compounds: Amount mg = mass to weigh, Solvent amount mL = volume and solvent name, Target Conc = µM and mg/L

Example:

| Cas number | Amount mg | Solvent amount mL | Target Conc (in rumen fluid) |
|---|---|---|---|
| 478-43-3 | 1.7 | 3 mL 0.1N NaOH | 25 µM (7.11 mg/L) |
| 478-43-3 | 3.4 | 3 mL 0.1N NaOH | 50 µM (14.21 mg/L) |
| (AB01 CAS) | | | 1 mg/ml (pre-existing) |

## Bottle Set Up CSV

Headers: `Internal bottle number | Sample name | Sample Type | Replicate number | Compound details`

- One row per compound/vehicle per bottle (long format)
- Combination treatments (2+ active compounds) produce multiple rows with the same bottle number
- Vehicle equalization solvents (plain NaOH, plain DMSO) included as their own rows
- Sample Type: "Single" if ≤1 active compound (vehicles don't count), "Combination" if 2+ active compounds
- Bottle numbers assigned from fixed pool per system
- Compound details format: `compound name + dose (volume)` — e.g. "Rhein 25 µM (250 µl)", "AB01 (60 µl)", "0.1N NaOH (250 µl)"

Example:

| Internal bottle number | Sample name | Sample Type | Replicate number | Compound details |
|---|---|---|---|---|
| 1 | Blank | Single | 1 | 0.1N NaOH (250 µl) |
| 3 | TMR | Single | 1 | 0.1N NaOH (250 µl) |
| 5 | AB01 | Single | 1 | AB01 (60 µl) |
| 5 | AB01 | Single | 1 | 0.1N NaOH (250 µl) |
| 7 | Rhein25 | Single | 1 | Rhein 25 µM (250 µl) |
| 14 | AB01 + Rhein25 | Combination | 1 | AB01 (60 µl) |
| 14 | AB01 + Rhein25 | Combination | 1 | Rhein 25 µM (250 µl) |

## Config Changes

### compounds.yaml — add CAS numbers

```yaml
AB01:
  type: pre_existing
  stock_concentration: "1 mg/ml"
  cas_number: "TBD"

rhein:
  display_name: "Rhein"
  mw: 284.22
  weighing_mw: 284.22
  cas_number: "478-43-3"
```

### New file: bottle_numbers.yaml

Fixed bottle number pools per system, defined once:

```yaml
system1:
  - 1
  - 3
  - 5
  - 7
  - 8
  - 10
  - 11
  - 12
  - 13
  - 14
  - 15
  - 16
  - 17
  - 18
  - 20
  - 22
  - 23
  - 26
  - 27
  - 28
  - 30
  - 31
  - 32
  - 34
  - 35
  - 36
system2:
  - "1.1"
  - "2.1"
  - "3.1"
  - "4.1"
  - "5.1"
  - "6.1"
  - "7.1"
  - "8.1"
  - "9.1"
  - "10.1"
  - "11.1"
  - "12.1"
  - "13.1"
  - "14.1"
  - "15.1"
  - "16.1"
  - "17.1"
  - "18.1"
```

### Experiment YAML — add system field

```yaml
experiment:
  date: "2026-02-23"
  output_name: "23-02-2026 Rhein"
  system: system1          # references bottle_numbers.yaml
```

## Code Changes

### New: scispot_writer.py

New module with two functions:
- `generate_compounds_csv(experiment_data, output_path)` — produces the Compounds CSV
- `generate_bottles_csv(experiment_data, bottle_numbers, output_path)` — produces the Bottle set up CSV

Reuses `resolve_additive()` from csv_writer.py for stock calculations.

### Modified: generate.py

After calling `generate_csv()`, also call both scispot_writer functions. Output filenames use `_compounds` and `_bottles` suffixes.

### Modified: config_loader.py

- Load `bottle_numbers.yaml` alongside `compounds.yaml`
- Resolve the `system` field from experiment YAML to the actual bottle number list
- Return bottle numbers in the experiment data dict

## Linking in SciSpot

The Compounds and Bottle set up CSVs are uploaded separately. Made links them manually in SciSpot's UI. No automated linking key is needed in the CSV output.
