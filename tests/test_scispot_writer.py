"""Tests for SciSpot CSV generation."""

import csv
import os
import tempfile

from config_loader import load_bottle_numbers, load_config
from scispot_writer import format_compound_detail, generate_bottles_csv, generate_compounds_csv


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
        "Compound",
        "Cas number",
        "Stock Prepared",
        "Amount (mg)",
        "Solvent amount (mL)",
        "Solvent",
        "Target Conc (µM)",
        "Target Conc (mg/mL)",
        "Silage (mg)",
        "Rumen fluid vol (mL)",
    ]
    # Should have rows for: AB01 + 5 Rhein doses = 6 data rows + 1 header
    assert len(rows) == 7
    # AB01 is first (pre-existing)
    ab01_row = rows[1]
    assert ab01_row[0] == "AB01"  # compound name (no dose suffix)
    assert ab01_row[2] == "Yes"  # Stock Prepared
    assert ab01_row[3] == "10"  # Amount mg from stock_amount_mg
    assert ab01_row[4] == "10"  # Solvent volume from stock_solvent_volume_mL
    assert ab01_row[5] == "H₂O"  # Solvent name
    assert ab01_row[6] == ""  # no molar target for pre-existing
    assert ab01_row[7] == "0.001"  # 1.0 × 60/1000/60 mg/mL
    assert ab01_row[8] == "1000"  # silage
    assert ab01_row[9] == "60"  # RF volume
    # Rhein rows should have CAS number 478-43-3
    rhein_row = rows[2]
    assert rhein_row[0] == "Rhein 25 µM"  # compound name includes dose
    assert rhein_row[1] == "478-43-3"
    assert rhein_row[2] == "Yes"  # Stock Prepared (has aliquot_uL + stock_volume_mL)
    assert rhein_row[5] == "0.1N NaOH"  # solvent name
    assert rhein_row[6] == "25"  # numeric µM value
    assert rhein_row[7] != ""  # has mg/mL target conc
    assert rhein_row[8] == "1000"  # silage
    assert rhein_row[9] == "60"  # RF volume


def test_generate_bottles_csv_rhein_system1(tmp_path):
    """Bottle set up CSV has one row per compound per bottle, long format."""
    config_path = os.path.join(
        os.path.dirname(__file__), "..", "23-02-2026", "230226_system1.yaml"
    )
    experiment_data = load_config(config_path)
    # Need system field for bottle numbers - add it manually for test
    bottle_nums = load_bottle_numbers()
    experiment_data["bottle_numbers"] = bottle_nums.get("system1", [])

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

    # First data row: Blank bottle with vehicle NaOH (rep 1)
    assert rows[1][1] == "Blank"
    assert rows[1][2] == "Single"
    assert rows[1][3] == "1"
    assert "NaOH" in rows[1][4]
    assert "250 µl" in rows[1][4]

    # First bottle number should be 1 (from system1 pool)
    assert rows[1][0] == "1"

    # Second data row: Blank rep 2 (replicates grouped together)
    assert rows[2][1] == "Blank"
    assert rows[2][3] == "2"

    # AB01 treatment: vehicle rows skipped, so 1 row x 2 replicates = 2 rows
    ab01_rows = [r for r in rows[1:] if r[1] == "AB01"]
    assert len(ab01_rows) == 2
    # Replicates should be consecutive
    ab01_idx = [i for i, r in enumerate(rows) if r[1] == "AB01"]
    assert ab01_idx[1] == ab01_idx[0] + 1

    # Combination treatment should be marked "Combination"
    combo_rows = [r for r in rows[1:] if "AB01 + Rhein25" in r[1]]
    assert len(combo_rows) == 4  # 2 compounds x 2 replicates
    assert all(r[2] == "Combination" for r in combo_rows)
