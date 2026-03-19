"""SciSpot CSV output generation for in vitro fermentation experiments."""

import csv
from calculator import (
    format_volume,
    um_to_mg_l,
    calc_direct_mass,
    calc_stock_mass,
    round_mass,
)
from csv_writer import resolve_additive, build_sample_name


def _clean_number(x):
    """Return int if value is a whole number, otherwise return as-is."""
    return int(x) if x == int(x) else x


def format_compound_detail(name, target_uM=None, target_mg_L=None, volume_uL=None):
    """Format the Compound details cell for the Bottle set up sheet.

    Format: 'name dose (volume)' — e.g. 'Rhein 25 µM (250 µl)', 'AB01 (60 µl)'
    """
    parts = [name]

    if target_uM is not None:
        parts.append(f"{_clean_number(target_uM)} µM")
    elif target_mg_L is not None:
        parts.append(f"{_clean_number(target_mg_L)} mg/L")

    if volume_uL is not None:
        vol = format_volume(volume_uL)
        parts_str = " ".join(parts)
        return f"{parts_str} ({vol})"

    return " ".join(parts)


def _is_vehicle(additive):
    """Return True if additive is a plain solvent vehicle (not a real compound).

    Vehicles are identified by exclusion: they have no compound reference,
    no target concentration, no stock_prep_note, and are not pre_existing.
    Examples: plain 0.1N NaOH, plain DMSO added for vehicle equalization.
    """
    if additive.get("type") == "pre_existing":
        return False
    if additive.get("compound"):
        return False
    if additive.get("target_uM") is not None:
        return False
    if additive.get("target_mg_L") is not None:
        return False
    if additive.get("stock_prep_note"):
        return False
    return True


def _format_target_conc_molar(additive):
    """Return the numeric molar target concentration (µM) for the compounds CSV."""
    if additive.get("type") == "pre_existing":
        return ""

    target_uM = additive.get("target_uM")
    if target_uM is not None:
        return str(_clean_number(target_uM))

    return ""


def _format_target_conc_mg_ml(additive):
    """Return the numeric mg/mL target concentration for the compounds CSV."""
    target_uM = additive.get("target_uM")
    target_mg_L = additive.get("target_mg_L")
    mw = additive.get("mw")

    if additive.get("type") == "pre_existing":
        return ""

    if target_uM is not None and mw is not None:
        mg_l = um_to_mg_l(target_uM, mw)
        mg_ml = mg_l / 1000
        return f"{mg_ml:.5f}".rstrip("0").rstrip(".")

    if target_mg_L is not None:
        mg_ml = target_mg_L / 1000
        return f"{mg_ml:.5f}".rstrip("0").rstrip(".")

    return ""


def _get_solvent_volume(additive):
    """Return the numeric solvent volume in mL, or empty string."""
    stock_volume_mL = additive.get("stock_volume_mL")
    if stock_volume_mL is not None:
        return str(_clean_number(stock_volume_mL))
    return ""


def _get_solvent_name(additive):
    """Return the solvent name, or empty string."""
    return additive.get("solvent", "")


def _get_additive_name(additive):
    """Get the display name for an additive.

    Prefers display_name, then compound ref, then name field.
    """
    if additive.get("display_name"):
        return additive["display_name"]
    if additive.get("compound"):
        return additive["compound"]
    return additive.get("name", "")


def _get_additive_volume(additive):
    """Get the volume in µL for an additive (volume_uL or aliquot_uL)."""
    return additive.get("volume_uL") or additive.get("aliquot_uL")


# ── Compounds CSV ──────────────────────────────────────────────────────────


def _collect_compound_rows(experiment_data, seen):
    """Collect compound rows from a single experiment, updating the seen set.

    Returns list of rows: [compound_name, cas_number, stock_prepared, amount_mg,
                           solvent_vol, solvent_name, target_molar, target_mg_ml,
                           silage_mg, rumen_fluid_vol]
    """
    defaults = experiment_data["defaults"]
    bottle_volume_mL = defaults["bottle_volume_mL"]
    rows = []

    for treatment in experiment_data["treatments"]:
        for additive in treatment.get("additives", []):
            if _is_vehicle(additive):
                continue

            compound_ref = additive.get("compound", additive.get("name", ""))
            target_uM = additive.get("target_uM")
            target_mg_L = additive.get("target_mg_L")
            volume_uL = additive.get("volume_uL")

            if additive.get("type") == "pre_existing":
                # Pre-existing compounds: include volume_uL in dedup key
                # so different doses (e.g. AB01 30 µl vs 60 µl) get separate rows
                dedup_key = (compound_ref, target_uM, target_mg_L, volume_uL)
            else:
                dedup_key = (compound_ref, target_uM, target_mg_L)

            if dedup_key in seen:
                continue
            seen.add(dedup_key)

            # CAS number
            cas_number = additive.get("cas_number", "")

            if additive.get("type") == "pre_existing":
                # ── Pre-existing stock ─────────────────────────────────
                # Name without dose suffix
                compound_name = _get_additive_name(additive)
                stock_prepared = "Yes"

                # Try explicit fields first, then fall back to library
                # stock fields (stock_volume_mL, aliquot_uL, target_mg_L)
                amount_mg_val = additive.get("stock_amount_mg")
                solvent_vol_val = additive.get("stock_solvent_volume_mL")

                if amount_mg_val is None and solvent_vol_val is None:
                    # Compute from library fields if available
                    lib_stock_vol = additive.get("stock_volume_mL")
                    lib_aliquot = additive.get("aliquot_uL")
                    lib_target_mg_L = additive.get("target_mg_L")
                    lib_target_uM = additive.get("target_uM")
                    mw = additive.get("mw")
                    weighing_mw = additive.get("weighing_mw", mw)

                    if lib_stock_vol is not None:
                        solvent_vol_val = lib_stock_vol

                    if lib_stock_vol and lib_aliquot:
                        if lib_target_mg_L is not None:
                            mg_L = lib_target_mg_L
                        elif lib_target_uM is not None and weighing_mw is not None:
                            mg_L = um_to_mg_l(lib_target_uM, weighing_mw)
                        else:
                            mg_L = None

                        if mg_L is not None:
                            mass = calc_stock_mass(
                                mg_L, bottle_volume_mL,
                                lib_aliquot, lib_stock_vol,
                            )
                            amount_mg_val = round_mass(mass)

                amount_mg = str(_clean_number(amount_mg_val)) if amount_mg_val else ""
                solvent_vol = str(_clean_number(solvent_vol_val)) if solvent_vol_val else ""
                solvent_name = additive.get("solvent", "")
                target_molar = ""
                # Calculate target mg/mL: stock_conc × volume / 1000 / bottle_vol
                stock_conc = additive.get("stock_concentration_mg_mL")
                vol_uL = additive.get("volume_uL")
                if stock_conc is not None and vol_uL is not None:
                    mg_ml = stock_conc * vol_uL / 1000 / bottle_volume_mL
                    target_mg_ml = f"{mg_ml:.5f}".rstrip("0").rstrip(".")
                else:
                    target_mg_ml = ""

            elif additive.get("aliquot_uL") and additive.get("stock_volume_mL"):
                # ── Stock solution ─────────────────────────────────────
                compound_name = _get_additive_name(additive)
                if target_uM is not None:
                    compound_name += f" {_clean_number(target_uM)} µM"
                elif target_mg_L is not None:
                    compound_name += f" {_clean_number(target_mg_L)} mg/L"

                stock_prepared = "Yes"
                mw = additive.get("mw")
                weighing_mw = additive.get("weighing_mw", mw)
                aliquot_uL = additive.get("aliquot_uL")
                stock_volume_mL = additive.get("stock_volume_mL")

                # Determine target in mg/L
                if target_uM is not None and weighing_mw is not None:
                    weighing_mg_L = um_to_mg_l(target_uM, weighing_mw)
                elif target_mg_L is not None:
                    weighing_mg_L = target_mg_L
                else:
                    weighing_mg_L = None

                if weighing_mg_L is not None:
                    mass = calc_stock_mass(
                        weighing_mg_L, bottle_volume_mL,
                        aliquot_uL, stock_volume_mL,
                    )
                    amount_mg = str(round_mass(mass))
                else:
                    amount_mg = ""

                solvent_vol = _get_solvent_volume(additive)
                solvent_name = _get_solvent_name(additive)
                target_molar = _format_target_conc_molar(additive)
                target_mg_ml = _format_target_conc_mg_ml(additive)

            else:
                # ── Direct weigh ───────────────────────────────────────
                # SciSpot calculates mass from target concentration
                compound_name = _get_additive_name(additive)
                if target_uM is not None:
                    compound_name += f" {_clean_number(target_uM)} µM"
                elif target_mg_L is not None:
                    compound_name += f" {_clean_number(target_mg_L)} mg/L"

                stock_prepared = "No"
                amount_mg = ""
                solvent_vol = ""
                solvent_name = ""
                target_molar = _format_target_conc_molar(additive)
                target_mg_ml = _format_target_conc_mg_ml(additive)

            scispot_id = additive.get("scispot_id", "")
            rows.append([compound_name, scispot_id, cas_number, stock_prepared,
                         amount_mg, solvent_vol, solvent_name, target_molar,
                         target_mg_ml, "1000", "60"])

    return rows


_COMPOUNDS_HEADER = [
    "Compound",
    "Compound ID",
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


def _write_compounds_csv(rows, output_path):
    """Write compound rows to CSV with standard header."""
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(_COMPOUNDS_HEADER)
        for row in rows:
            writer.writerow(row)


def generate_compounds_csv(experiment_data, output_path):
    """Generate a compounds CSV for SciSpot from a single experiment config."""
    generate_compounds_csv_multi([experiment_data], output_path)


def generate_compounds_csv_multi(all_data, output_path):
    """Generate a combined compounds CSV from multiple experiment configs.

    Deduplicates compounds across all systems.
    """
    seen = set()
    all_rows = []
    for experiment_data in all_data:
        all_rows.extend(_collect_compound_rows(experiment_data, seen))
    _write_compounds_csv(all_rows, output_path)


# ── Bottles CSV ────────────────────────────────────────────────────────────


def _process_treatments(experiment_data):
    """Pre-process treatments: resolve additives, build sample names and
    compound detail strings. Returns list of processed treatment dicts."""
    defaults = experiment_data["defaults"]
    bottle_volume_mL = defaults["bottle_volume_mL"]

    processed = []
    for treatment in experiment_data["treatments"]:
        resolved_list = [
            resolve_additive(add, bottle_volume_mL)
            for add in treatment.get("additives", [])
        ]
        sample_name = build_sample_name(treatment, resolved_list)

        # Count active compounds (non-vehicle)
        additives = treatment.get("additives", [])
        active_count = sum(1 for add in additives if not _is_vehicle(add))
        has_active = active_count > 0
        sample_type = "Combination" if active_count >= 2 else "Single"

        # Build compound detail strings and IDs for each additive.
        # Skip vehicles when the bottle has at least one active compound.
        compound_details = []
        compound_ids = []
        for additive, resolved in zip(additives, resolved_list):
            if has_active and _is_vehicle(additive):
                continue
            name = _get_additive_name(additive)
            target_uM = resolved.get("target_uM")
            target_mg_L = resolved.get("display_mg_L") if target_uM is None else None
            volume_uL = _get_additive_volume(additive)
            detail = format_compound_detail(
                name=name,
                target_uM=target_uM,
                target_mg_L=target_mg_L,
                volume_uL=volume_uL,
            )
            compound_details.append(detail)
            compound_ids.append(additive.get("scispot_id", ""))

        # Vehicle-only bottles: merge all vehicle details into one row
        if not has_active and len(compound_details) > 1:
            compound_details = [" + ".join(compound_details)]

        processed.append({
            "sample_name": sample_name,
            "sample_type": sample_type,
            "compound_details": compound_details,
            "compound_ids": compound_ids,
        })

    return processed


def _build_bottle_rows(experiment_data):
    """Build bottle rows for a single experiment config.

    Returns list of rows: [bottle_num, sample_name, sample_type, rep, detail]
    Replicates are grouped together by treatment so that e.g. bottle 1 (Blank rep 1)
    and bottle 14 (Blank rep 2) appear on consecutive rows.
    """
    defaults = experiment_data["defaults"]
    num_replicates = defaults.get("replicates", 2)
    bottle_numbers = experiment_data.get("bottle_numbers", [])
    processed = _process_treatments(experiment_data)
    num_treatments = len(processed)

    # Build a mapping: (treatment_idx, rep) -> bottle_number
    # Bottles are assigned rep-by-rep in the pool (rep1 first, then rep2, etc.)
    bottle_map = {}
    bottle_idx = 0
    for rep in range(1, num_replicates + 1):
        for t_idx in range(num_treatments):
            if bottle_idx < len(bottle_numbers):
                bottle_map[(t_idx, rep)] = str(bottle_numbers[bottle_idx])
            else:
                bottle_map[(t_idx, rep)] = str(bottle_idx + 1)
            bottle_idx += 1

    # Output grouped by treatment, replicates consecutive
    rows = []
    for t_idx, proc in enumerate(processed):
        sample_num = str(t_idx + 1)
        for rep in range(1, num_replicates + 1):
            bottle_num = bottle_map[(t_idx, rep)]

            if not proc["compound_details"]:
                rows.append([
                    bottle_num,
                    sample_num,
                    proc["sample_name"],
                    proc["sample_type"],
                    str(rep),
                    "",
                    "",
                ])
            else:
                details = proc["compound_details"]
                ids = proc["compound_ids"]
                for i, detail in enumerate(details):
                    cid = ids[i] if i < len(ids) else ""
                    rows.append([
                        bottle_num,
                        sample_num,
                        proc["sample_name"],
                        proc["sample_type"],
                        str(rep),
                        detail,
                        cid,
                    ])

    return rows


_BOTTLES_HEADER = [
    "Internal bottle number",
    "Sample number",
    "Sample name",
    "Sample Type",
    "Replicate number",
    "Compound details",
    "Compound ID",
]


def _write_bottles_csv(rows, output_path):
    """Write bottle rows to CSV with standard header."""
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(_BOTTLES_HEADER)
        for row in rows:
            writer.writerow(row)


def generate_bottles_csv(experiment_data, output_path):
    """Generate a Bottle set up CSV for SciSpot from a single experiment config."""
    generate_bottles_csv_multi([experiment_data], output_path)


def generate_bottles_csv_multi(all_data, output_path):
    """Generate a combined Bottle set up CSV from multiple experiment configs.

    Each system's bottles are listed sequentially.
    """
    all_rows = []
    for experiment_data in all_data:
        all_rows.extend(_build_bottle_rows(experiment_data))
    _write_bottles_csv(all_rows, output_path)
