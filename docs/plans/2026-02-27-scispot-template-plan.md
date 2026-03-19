# SciSpot Template Integration — Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Add SciSpot-compatible CSV output (Compounds + Bottle set up) alongside the existing lab planning CSV.

**Architecture:** New `scispot_writer.py` module generates two CSVs from the same YAML config + compound library. Bottle numbers come from a fixed pool in `bottle_numbers.yaml`, selected by a `system` field in each experiment YAML. Existing CSV output unchanged.

**Tech Stack:** Python 3.13, PyYAML, csv module, pytest (new)

**Design doc:** `docs/plans/2026-02-27-scispot-template-design.md`

---

### Task 1: Set up test infrastructure

**Files:**
- Create: `tests/__init__.py`
- Create: `tests/test_scispot_writer.py`

**Step 1: Install pytest**

Run: `pip3 install pytest`

**Step 2: Create test directory and empty init**

Create `tests/__init__.py` (empty file).

**Step 3: Create test file with first failing test**

Create `tests/test_scispot_writer.py`:

```python
"""Tests for SciSpot CSV generation."""

from scispot_writer import format_compound_detail


def test_format_compound_detail_with_volume():
    """Active compound with volume shows name + dose + volume."""
    result = format_compound_detail(
        name="Rhein",
        target_uM=25,
        target_mg_L=7.11,
        volume_uL=250,
    )
    assert result == "Rhein 25 µM (250 µl)"


def test_format_compound_detail_pre_existing():
    """Pre-existing compound shows name + volume."""
    result = format_compound_detail(
        name="AB01",
        volume_uL=60,
    )
    assert result == "AB01 (60 µl)"


def test_format_compound_detail_vehicle():
    """Vehicle shows name + volume."""
    result = format_compound_detail(
        name="0.1N NaOH",
        volume_uL=250,
    )
    assert result == "0.1N NaOH (250 µl)"


def test_format_compound_detail_mg_l_only():
    """Compound dosed in mg/L (no µM) shows mg/L."""
    result = format_compound_detail(
        name="AB02",
        target_mg_L=4,
        volume_uL=60,
    )
    assert result == "AB02 4 mg/L (60 µl)"
```

**Step 4: Run tests to verify they fail**

Run: `cd "/Users/danielneef/Projects/In vitro Planning" && python3 -m pytest tests/test_scispot_writer.py -v`

Expected: FAIL — `ModuleNotFoundError: No module named 'scispot_writer'`

**Step 5: Commit**

```bash
git add tests/
git commit -m "test: add test infrastructure and first scispot_writer tests"
```

---

### Task 2: Create scispot_writer.py with format_compound_detail

**Files:**
- Create: `scispot_writer.py`

**Step 1: Implement `format_compound_detail`**

Create `scispot_writer.py`:

```python
"""SciSpot CSV output generation for in vitro fermentation experiments."""

import csv
from calculator import format_volume


def format_compound_detail(name, target_uM=None, target_mg_L=None, volume_uL=None):
    """Format the Compound details cell for the Bottle set up sheet.

    Format: 'name dose (volume)' — e.g. 'Rhein 25 µM (250 µl)', 'AB01 (60 µl)'
    """
    parts = [name]

    if target_uM is not None:
        um_str = int(target_uM) if target_uM == int(target_uM) else target_uM
        parts.append(f"{um_str} µM")
    elif target_mg_L is not None:
        if target_mg_L == int(target_mg_L):
            parts.append(f"{int(target_mg_L)} mg/L")
        else:
            parts.append(f"{target_mg_L} mg/L")

    if volume_uL is not None:
        vol = format_volume(volume_uL)
        parts_str = " ".join(parts)
        return f"{parts_str} ({vol})"

    return " ".join(parts)
```

**Step 2: Run tests**

Run: `cd "/Users/danielneef/Projects/In vitro Planning" && python3 -m pytest tests/test_scispot_writer.py -v`

Expected: All 4 tests PASS.

**Step 3: Commit**

```bash
git add scispot_writer.py
git commit -m "feat: add format_compound_detail for SciSpot bottle set up"
```

---

### Task 3: Add bottle_numbers.yaml and config loading

**Files:**
- Create: `bottle_numbers.yaml`
- Modify: `config_loader.py`

**Step 1: Write failing test for bottle number loading**

Add to `tests/test_scispot_writer.py`:

```python
from config_loader import load_bottle_numbers


def test_load_bottle_numbers():
    """Loads bottle number pools from YAML."""
    bottles = load_bottle_numbers()
    assert "system1" in bottles
    assert "system2" in bottles
    assert bottles["system1"][0] == 1
    assert bottles["system1"][-1] == 36
    assert len(bottles["system1"]) == 26
    assert bottles["system2"][0] == "1.1"
    assert len(bottles["system2"]) == 18
```

**Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/test_scispot_writer.py::test_load_bottle_numbers -v`

Expected: FAIL — `ImportError: cannot import name 'load_bottle_numbers'`

**Step 3: Create `bottle_numbers.yaml`**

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

**Step 4: Add `load_bottle_numbers` to `config_loader.py`**

Add after `load_compounds_library()` (around line 27):

```python
def load_bottle_numbers(config_dir=None):
    """Load the bottle_numbers.yaml file.

    Searches in the config directory, then the script directory.
    """
    search_dirs = []
    if config_dir:
        search_dirs.append(config_dir)
    search_dirs.append(os.path.dirname(os.path.abspath(__file__)))

    for d in search_dirs:
        path = os.path.join(d, "bottle_numbers.yaml")
        if os.path.exists(path):
            return load_yaml(path)
    return {}
```

**Step 5: Update `load_config` to include bottle numbers**

In `config_loader.py`, in the `load_config()` function, after loading the compound library (around line 43), add:

```python
    # Load bottle numbers
    bottle_numbers = load_bottle_numbers(config_dir)
    system = experiment.get("system")
    system_bottles = bottle_numbers.get(system, []) if system else []
```

And add `"bottle_numbers": system_bottles` to the return dict (around line 66):

```python
    return {
        "experiment": experiment,
        "defaults": defaults,
        "compounds": compounds,
        "treatments": treatments,
        "bottle_numbers": system_bottles,
    }
```

**Step 6: Run tests**

Run: `python3 -m pytest tests/test_scispot_writer.py -v`

Expected: All tests PASS.

**Step 7: Commit**

```bash
git add bottle_numbers.yaml config_loader.py tests/test_scispot_writer.py
git commit -m "feat: add bottle_numbers.yaml and loading in config_loader"
```

---

### Task 4: Add CAS numbers to compounds.yaml

**Files:**
- Modify: `compounds.yaml`

**Step 1: Add `cas_number` field to each compound**

Look up CAS numbers for known compounds and add them. For internal codes (AB01, AB02) use empty string.

```yaml
AB01:
  type: pre_existing
  stock_concentration: "1 mg/ml"
  cas_number: ""

AB02:
  type: prepared
  solvent: DMSO
  stock_volume_mL: 5
  aliquot_uL: 30
  cas_number: ""

humic_acid:
  display_name: "Humic Acid"
  dose_type: direct_mass
  cas_number: "1415-93-6"

menadione_sodium_bisulfite:
  display_name: "Menadione sodium bisulfite"
  mw: 276.24
  weighing_mw: 276.24
  cas_number: "130-37-0"

fmn_na:
  display_name: "FMN-Na (riboflavin-5′-phosphate)"
  mw: 478.33
  weighing_mw: 478.33
  cas_number: "130-40-5"

nqs:
  display_name: "1,2-Naphthoquinone-4-sulfonate, sodium (NQS)"
  mw: 260.20
  weighing_mw: 260.20
  cas_number: "521-24-4"

aqds:
  display_name: "Disodium Anthraquinone-2,6-disulfonate"
  mw: 412.30
  weighing_mw: 412.30
  cas_number: "853-68-9"

folic_acid:
  display_name: "Folic Acid"
  mw: 441.40
  weighing_mw: 441.40
  cas_number: "59-30-3"

myo_inositol:
  display_name: "myo-Inositol"
  mw: 180.16
  weighing_mw: 180.16
  cas_number: "87-89-8"

rhein:
  display_name: "Rhein"
  mw: 284.22
  weighing_mw: 284.22
  cas_number: "478-43-3"
```

**Step 2: Run existing code to verify nothing breaks**

Run: `python3 generate.py 23-02-2026/230226_system1.yaml`

Expected: Same CSV output as before — CAS number field is ignored by the old writer.

**Step 3: Commit**

```bash
git add compounds.yaml
git commit -m "feat: add CAS numbers to compounds library"
```

---

### Task 5: Implement generate_compounds_csv

**Files:**
- Modify: `scispot_writer.py`
- Modify: `tests/test_scispot_writer.py`

**Step 1: Write failing test**

Add to `tests/test_scispot_writer.py`:

```python
import csv
import os
import tempfile
from config_loader import load_config
from scispot_writer import generate_compounds_csv


def test_generate_compounds_csv_rhein_system1(tmp_path):
    """Compounds CSV for system1 has one row per compound-at-dose."""
    config_path = os.path.join(
        os.path.dirname(__file__), "..", "23-02-2026", "230226_system1.yaml"
    )
    experiment_data = load_config(config_path)
    output_path = str(tmp_path / "compounds.csv")

    generate_compounds_csv(experiment_data, output_path)

    with open(output_path, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        rows = list(reader)

    # Header
    assert rows[0] == [
        "Cas number",
        "Amount mg",
        "Solvent amount mL",
        "Target Conc (in rumen fluid)",
    ]
    # Should have rows for: AB01 + 5 Rhein doses = 6 data rows + 1 header
    assert len(rows) == 7
    # Rhein 25 µM row should have CAS number 478-43-3
    rhein_25_row = rows[1]
    assert rhein_25_row[0] == "478-43-3"
    assert rhein_25_row[3] != ""  # has target conc
```

**Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/test_scispot_writer.py::test_generate_compounds_csv_rhein_system1 -v`

Expected: FAIL — `ImportError: cannot import name 'generate_compounds_csv'`

**Step 3: Implement `generate_compounds_csv`**

Add to `scispot_writer.py`:

```python
from calculator import (
    um_to_mg_l,
    calc_stock_mass,
    round_mass,
    format_volume,
)
from csv_writer import resolve_additive


def generate_compounds_csv(experiment_data, output_path):
    """Generate the SciSpot Compounds CSV.

    One row per unique compound-at-dose. Columns:
    Cas number | Amount mg | Solvent amount mL | Target Conc (in rumen fluid)
    """
    defaults = experiment_data["defaults"]
    bottle_volume_mL = defaults["bottle_volume_mL"]

    # Collect unique compound-at-dose entries
    seen = set()
    compound_rows = []

    for treatment in experiment_data["treatments"]:
        for additive in treatment.get("additives", []):
            resolved = resolve_additive(additive, bottle_volume_mL)

            # Skip vehicles (no compound ref and no target concentration)
            is_vehicle = (
                not additive.get("compound")
                and resolved.get("target_uM") is None
                and resolved.get("display_mg_L") is None
                and additive.get("type") != "pre_existing"
                and not additive.get("stock_prep_note")
            )
            if is_vehicle:
                continue

            # Build a dedup key
            compound_ref = additive.get("compound", additive.get("name", ""))
            target_uM = resolved.get("target_uM")
            target_mg_L = resolved.get("display_mg_L")
            dedup_key = (compound_ref, target_uM, target_mg_L)
            if dedup_key in seen:
                continue
            seen.add(dedup_key)

            # Get CAS number
            cas = additive.get("cas_number", "")

            # Build row
            if resolved["is_pre_existing"]:
                stock_conc = additive.get("stock_concentration", "")
                compound_rows.append([
                    cas,
                    "",
                    "",
                    f"{stock_conc} (pre-existing)",
                ])
            else:
                # Amount mg
                amount_mg = ""
                if resolved["stock_prep"] and not additive.get("stock_prep_note"):
                    stock_mass = calc_stock_mass(
                        um_to_mg_l(target_uM, additive.get("weighing_mw", additive.get("mw", 0)))
                        if target_uM else (target_mg_L or 0),
                        bottle_volume_mL,
                        additive.get("aliquot_uL", 1),
                        additive.get("stock_volume_mL", 1),
                    )
                    amount_mg = str(round_mass(stock_mass))

                # Solvent amount
                solvent_amount = ""
                stock_vol = additive.get("stock_volume_mL")
                solvent = additive.get("solvent")
                if stock_vol and solvent:
                    vol = int(stock_vol) if stock_vol == int(stock_vol) else stock_vol
                    solvent_amount = f"{vol} mL {solvent}"

                # Target conc
                target_conc = ""
                if target_uM is not None and target_mg_L is not None:
                    um_str = int(target_uM) if target_uM == int(target_uM) else target_uM
                    mg_l_str = f"{target_mg_L:.2f}".rstrip("0").rstrip(".")
                    target_conc = f"{um_str} µM ({mg_l_str} mg/L)"
                elif target_mg_L is not None:
                    if target_mg_L == int(target_mg_L):
                        target_conc = f"{int(target_mg_L)} mg/L"
                    else:
                        target_conc = f"{target_mg_L} mg/L"

                compound_rows.append([cas, amount_mg, solvent_amount, target_conc])

    # Write CSV
    header = [
        "Cas number",
        "Amount mg",
        "Solvent amount mL",
        "Target Conc (in rumen fluid)",
    ]
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        for row in compound_rows:
            writer.writerow(row)

    return output_path
```

**Step 4: Run tests**

Run: `python3 -m pytest tests/test_scispot_writer.py -v`

Expected: All tests PASS.

**Step 5: Commit**

```bash
git add scispot_writer.py tests/test_scispot_writer.py
git commit -m "feat: add generate_compounds_csv for SciSpot"
```

---

### Task 6: Implement generate_bottles_csv

**Files:**
- Modify: `scispot_writer.py`
- Modify: `tests/test_scispot_writer.py`

**Step 1: Write failing test**

Add to `tests/test_scispot_writer.py`:

```python
from scispot_writer import generate_bottles_csv


def test_generate_bottles_csv_rhein_system1(tmp_path):
    """Bottle set up CSV has one row per compound per bottle, long format."""
    config_path = os.path.join(
        os.path.dirname(__file__), "..", "23-02-2026", "230226_system1.yaml"
    )
    experiment_data = load_config(config_path)
    output_path = str(tmp_path / "bottles.csv")

    generate_bottles_csv(experiment_data, output_path)

    with open(output_path, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        rows = list(reader)

    # Header
    assert rows[0] == [
        "Internal bottle number",
        "Sample name",
        "Sample Type",
        "Replicate number",
        "Compound details",
    ]

    # First row: Blank bottle with vehicle
    assert rows[1][1] == "Blank"
    assert rows[1][2] == "Single"
    assert rows[1][3] == "1"
    assert "NaOH" in rows[1][4]
    assert "250 µl" in rows[1][4]

    # AB01 treatment should have 2 rows (AB01 + vehicle) per replicate
    ab01_rows = [r for r in rows[1:] if r[1] == "AB01"]
    assert len(ab01_rows) == 4  # 2 additives × 2 replicates

    # Combination treatment should be marked "Combination"
    combo_rows = [r for r in rows[1:] if "AB01 + Rhein25" in r[1]]
    assert len(combo_rows) == 4  # 2 compounds × 2 replicates
    assert all(r[2] == "Combination" for r in combo_rows)

    # Bottle numbers should come from system1 pool
    assert rows[1][0] == "1"  # first bottle in system1
```

**Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/test_scispot_writer.py::test_generate_bottles_csv_rhein_system1 -v`

Expected: FAIL — `ImportError: cannot import name 'generate_bottles_csv'`

**Step 3: Implement `generate_bottles_csv`**

Add to `scispot_writer.py`:

```python
from csv_writer import resolve_additive, build_sample_name


def _count_active_compounds(additives):
    """Count active (non-vehicle) compounds in a treatment's additive list."""
    count = 0
    for additive in additives:
        if additive.get("compound") or additive.get("type") == "pre_existing":
            count += 1
        elif additive.get("target_uM") is not None or additive.get("target_mg_L") is not None:
            count += 1
        elif additive.get("stock_prep_note"):
            count += 1
    return count


def _build_detail_rows(treatment, resolved_list, bottle_volume_mL):
    """Build compound detail strings for a single treatment.

    Returns list of compound detail strings (one per additive).
    """
    details = []
    for additive, resolved in zip(treatment.get("additives", []), resolved_list):
        name = additive.get("display_name", additive.get("compound", additive.get("name", "")))
        detail = format_compound_detail(
            name=name,
            target_uM=resolved.get("target_uM"),
            target_mg_L=resolved.get("display_mg_L") if not resolved.get("target_uM") else None,
            volume_uL=additive.get("volume_uL") or additive.get("aliquot_uL"),
        )
        details.append(detail)
    return details


def generate_bottles_csv(experiment_data, output_path):
    """Generate the SciSpot Bottle set up CSV.

    One row per compound/vehicle per bottle. Columns:
    Internal bottle number | Sample name | Sample Type | Replicate number | Compound details
    """
    defaults = experiment_data["defaults"]
    bottle_volume_mL = defaults["bottle_volume_mL"]
    bottle_numbers = experiment_data.get("bottle_numbers", [])

    # Process treatments
    processed = []
    for treatment in experiment_data["treatments"]:
        resolved_list = []
        for additive in treatment.get("additives", []):
            resolved_list.append(resolve_additive(additive, bottle_volume_mL))
        sample_name = build_sample_name(treatment, resolved_list)
        active_count = _count_active_compounds(treatment.get("additives", []))
        sample_type = "Combination" if active_count >= 2 else "Single"
        details = _build_detail_rows(treatment, resolved_list, bottle_volume_mL)
        replicates = treatment.get("replicates", defaults.get("replicates", 2))
        processed.append({
            "sample_name": sample_name,
            "sample_type": sample_type,
            "details": details,
            "replicates": replicates,
        })

    # Build rows, assigning bottle numbers
    header = [
        "Internal bottle number",
        "Sample name",
        "Sample Type",
        "Replicate number",
        "Compound details",
    ]
    rows = []
    bottle_idx = 0

    for rep in range(1, max(p["replicates"] for p in processed) + 1):
        for proc in processed:
            if rep > proc["replicates"]:
                continue
            bottle_id = str(bottle_numbers[bottle_idx]) if bottle_idx < len(bottle_numbers) else str(bottle_idx + 1)
            for detail in proc["details"]:
                rows.append([
                    bottle_id,
                    proc["sample_name"],
                    proc["sample_type"],
                    str(rep),
                    detail,
                ])
            bottle_idx += 1

    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        for row in rows:
            writer.writerow(row)

    return output_path
```

**Step 4: Run tests**

Run: `python3 -m pytest tests/test_scispot_writer.py -v`

Expected: All tests PASS.

**Step 5: Commit**

```bash
git add scispot_writer.py tests/test_scispot_writer.py
git commit -m "feat: add generate_bottles_csv for SciSpot"
```

---

### Task 7: Wire up generate.py to produce all three outputs

**Files:**
- Modify: `generate.py`

**Step 1: Write failing test**

Add to `tests/test_scispot_writer.py`:

```python
import subprocess


def test_generate_produces_three_files(tmp_path):
    """Running generate.py produces old CSV + two SciSpot CSVs."""
    # Copy a config to tmp_path so output goes there
    import shutil
    src = os.path.join(os.path.dirname(__file__), "..", "23-02-2026", "230226_system1.yaml")
    dst = str(tmp_path / "230226_system1.yaml")
    shutil.copy(src, dst)

    result = subprocess.run(
        ["python3", "generate.py", dst],
        capture_output=True, text=True,
        cwd=os.path.join(os.path.dirname(__file__), ".."),
    )
    assert result.returncode == 0

    files = os.listdir(tmp_path)
    yaml_excluded = [f for f in files if not f.endswith(".yaml")]
    assert len(yaml_excluded) == 3  # old CSV + compounds + bottles
    assert any("_compounds.csv" in f for f in files)
    assert any("_bottles.csv" in f for f in files)
```

**Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/test_scispot_writer.py::test_generate_produces_three_files -v`

Expected: FAIL — only 1 CSV produced.

**Step 3: Update `generate.py`**

Replace `generate.py` with:

```python
#!/usr/bin/env python3
"""CLI entry point: python generate.py <config.yaml> → outputs CSV files"""

import sys
import os
from config_loader import load_config
from csv_writer import generate_csv
from scispot_writer import generate_compounds_csv, generate_bottles_csv


def main():
    if len(sys.argv) < 2:
        print("Usage: python generate.py <config.yaml>", file=sys.stderr)
        sys.exit(1)

    config_path = sys.argv[1]
    if not os.path.exists(config_path):
        print(f"Error: config file not found: {config_path}", file=sys.stderr)
        sys.exit(1)

    experiment_data = load_config(config_path)

    # Determine output filename from output_name or experiment date
    output_name = experiment_data["experiment"].get("output_name")
    if not output_name:
        date = experiment_data["experiment"].get("date", "output")
        if "-" in str(date) and len(str(date)) == 10:
            parts = str(date).split("-")
            output_name = f"{parts[2]}-{parts[1]}-{parts[0]}"
        else:
            output_name = str(date)

    output_dir = os.path.dirname(os.path.abspath(config_path))

    # Generate old-style CSV (unchanged)
    old_csv_path = os.path.join(output_dir, f"{output_name}.csv")
    generate_csv(experiment_data, old_csv_path)
    print(f"Generated: {old_csv_path}")

    # Generate SciSpot CSVs
    compounds_path = os.path.join(output_dir, f"{output_name}_compounds.csv")
    generate_compounds_csv(experiment_data, compounds_path)
    print(f"Generated: {compounds_path}")

    bottles_path = os.path.join(output_dir, f"{output_name}_bottles.csv")
    generate_bottles_csv(experiment_data, bottles_path)
    print(f"Generated: {bottles_path}")


if __name__ == "__main__":
    main()
```

**Step 4: Run all tests**

Run: `python3 -m pytest tests/ -v`

Expected: All tests PASS.

**Step 5: Manual smoke test with real config**

Run: `python3 generate.py 23-02-2026/230226_system1.yaml`

Expected: Three files generated. Inspect the two SciSpot CSVs to verify format.

**Step 6: Commit**

```bash
git add generate.py
git commit -m "feat: generate.py now outputs SciSpot CSVs alongside old format"
```

---

### Task 8: Add system field to existing experiment YAMLs

**Files:**
- Modify: `23-02-2026/230226_system1.yaml`
- Modify: `23-02-2026/230226_system2.yaml`

**Step 1: Add system field to system1 YAML**

Add `system: system1` under `experiment:` in `230226_system1.yaml`.

**Step 2: Add system field to system2 YAML**

Add `system: system2` under `experiment:` in `230226_system2.yaml`.

**Step 3: Run generate on both to verify**

Run:
```bash
python3 generate.py 23-02-2026/230226_system1.yaml
python3 generate.py 23-02-2026/230226_system2.yaml
```

Expected: Three files each. Bottle numbers in `_bottles.csv` should match the fixed pools (system1: 1, 3, 5... / system2: 1.1, 2.1, 3.1...).

**Step 4: Commit**

```bash
git add 23-02-2026/
git commit -m "feat: add system field to existing experiment YAMLs"
```

---

### Task 9: Final integration test and cleanup

**Step 1: Run full test suite**

Run: `python3 -m pytest tests/ -v`

Expected: All tests PASS.

**Step 2: Manually inspect SciSpot CSVs**

Open `23-02-2026/23-02-2026 Rhein_compounds.csv` and `23-02-2026/23-02-2026 Rhein_bottles.csv`. Verify:
- Compounds CSV has correct CAS numbers, amounts, and target concentrations
- Bottles CSV has correct bottle numbers, sample types, and compound details with volumes
- Combination treatments are marked correctly
- Vehicle rows are present for all bottles

**Step 3: Verify old CSV is unchanged**

Run: `diff <original old CSV> <new old CSV>` — should be identical.

**Step 4: Commit any final fixes**

```bash
git add -A
git commit -m "chore: final cleanup for SciSpot template integration"
```
