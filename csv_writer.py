"""CSV output generation for in vitro fermentation experiments."""

import csv
from calculator import (
    um_to_mg_l,
    calc_direct_mass,
    calc_stock_mass,
    round_mass,
    format_mass,
    format_stock_instruction,
    format_volume,
    format_pre_existing_column,
    format_concentration_suffix,
)


def resolve_additive(additive, bottle_volume_mL):
    """Resolve an additive's calculated values.

    Returns a dict with:
        - display_mg_L: mg/L for display in sample name (or None)
        - target_uM: µM concentration (or None)
        - dose_text: text for the additive column (e.g., '300 µl', '30 mg')
        - stock_prep: text for stock prep column (e.g., '27.6 mg in 10 mL H₂O') or None
        - is_pre_existing: whether this is a pre-existing stock compound
    """
    result = {
        "display_mg_L": None,
        "target_uM": None,
        "dose_text": "",
        "stock_prep": None,
        "is_pre_existing": False,
    }

    # Allow manual stock prep note to override auto-calculation
    if additive.get("stock_prep_note"):
        result["stock_prep"] = additive["stock_prep_note"]
        volume_uL = additive.get("volume_uL")
        if volume_uL is not None:
            result["dose_text"] = format_volume(volume_uL)
        # Resolve concentration for SciSpot compound details
        target_uM = additive.get("target_uM")
        target_mg_L = additive.get("target_mg_L")
        mw = additive.get("mw")
        if target_uM is not None:
            result["target_uM"] = target_uM
            if mw:
                result["display_mg_L"] = round(target_uM * mw / 1000, 2)
        elif target_mg_L is not None:
            result["display_mg_L"] = target_mg_L
        return result

    additive_type = additive.get("type")
    dose_type = additive.get("dose_type")

    # Pre-existing compound (e.g., AB01) - has its own named column
    if additive_type == "pre_existing":
        result["is_pre_existing"] = True
        volume_uL = additive.get("volume_uL")
        stock_conc = additive.get("stock_concentration", "1 mg/ml")
        result["dose_text"] = format_pre_existing_column(volume_uL, stock_conc)
        return result

    # Determine target_mg_L for display and for stock calculation
    target_uM = additive.get("target_uM")
    target_mg_L = additive.get("target_mg_L")
    mw = additive.get("mw")
    weighing_mw = additive.get("weighing_mw", mw)

    if target_uM is not None and mw is not None:
        display_mg_L = um_to_mg_l(target_uM, mw)
        weighing_mg_L = um_to_mg_l(target_uM, weighing_mw) if weighing_mw else display_mg_L
        result["target_uM"] = target_uM
        result["display_mg_L"] = display_mg_L
    elif target_mg_L is not None:
        display_mg_L = target_mg_L
        weighing_mg_L = target_mg_L
        result["display_mg_L"] = display_mg_L
    else:
        display_mg_L = None
        weighing_mg_L = None

    # Direct mass dosing (weigh compound directly into bottle)
    if dose_type == "direct_mass" and weighing_mg_L is not None:
        mass = calc_direct_mass(weighing_mg_L, bottle_volume_mL)
        result["dose_text"] = format_mass(mass)
        return result

    # Stock solution dosing
    aliquot_uL = additive.get("aliquot_uL")
    stock_volume_mL = additive.get("stock_volume_mL")
    solvent = additive.get("solvent")

    if aliquot_uL is not None and stock_volume_mL is not None and weighing_mg_L is not None:
        # Prepared stock: show aliquot volume, calculate stock mass
        result["dose_text"] = format_volume(aliquot_uL)
        stock_mass = calc_stock_mass(weighing_mg_L, bottle_volume_mL, aliquot_uL, stock_volume_mL)
        if solvent:
            result["stock_prep"] = format_stock_instruction(stock_mass, stock_volume_mL, solvent)
        return result

    # Volume-only additive (e.g., DMSO solvent control, or pre-mixed stock)
    volume_uL = additive.get("volume_uL")
    if volume_uL is not None:
        result["dose_text"] = format_volume(volume_uL)
        return result

    return result


def build_sample_name(treatment, resolved_additives):
    """Build the full sample name including auto-generated concentration suffixes."""
    base_name = treatment["name"]

    # Collect concentration suffixes from non-pre-existing additives
    suffixes = []
    for additive, resolved in zip(treatment.get("additives", []), resolved_additives):
        if resolved["is_pre_existing"]:
            continue
        suffix = format_concentration_suffix(
            target_uM=resolved.get("target_uM"),
            target_mg_L=resolved.get("display_mg_L"),
        )
        if suffix:
            suffixes.append(suffix)

    if suffixes:
        return base_name + " " + " ".join(suffixes)
    return base_name


def find_pre_existing_compounds(experiment_data):
    """Find all pre-existing compounds used across treatments. Returns list of compound names."""
    compounds = experiment_data.get("compounds", {})
    pre_existing = []
    for name, props in compounds.items():
        if props.get("type") == "pre_existing":
            pre_existing.append(name)
    return pre_existing


def generate_csv(experiment_data, output_path):
    """Generate the experiment CSV file."""
    defaults = experiment_data["defaults"]
    bottle_volume_mL = defaults["bottle_volume_mL"]

    # Identify pre-existing compound columns
    pre_existing_names = find_pre_existing_compounds(experiment_data)

    # Process all treatments
    processed_treatments = []
    for treatment in experiment_data["treatments"]:
        resolved = []
        for additive in treatment.get("additives", []):
            resolved.append(resolve_additive(additive, bottle_volume_mL))
        sample_name = build_sample_name(treatment, resolved)
        processed_treatments.append({
            "treatment": treatment,
            "resolved": resolved,
            "sample_name": sample_name,
        })

    # Build header
    header = ["Bottle", "Sample"]
    for name in pre_existing_names:
        header.append(name.upper() if name == name.lower() else name)
    header.append("Additive 1")
    header.append("")  # Stock prep for Additive 1
    header.append("Additive 2")
    header.append("")  # Stock prep for Additive 2
    header.append("")  # Trailing empty column

    # Build rows
    rows = []
    bottle_num = 1
    for proc in processed_treatments:
        treatment = proc["treatment"]
        resolved_list = proc["resolved"]
        sample_name = proc["sample_name"]
        replicates = treatment.get("replicates", defaults.get("replicates", 2))

        # Separate pre-existing and other additives
        pre_existing_values = {}
        other_additives = []
        for additive, resolved in zip(treatment.get("additives", []), resolved_list):
            if resolved["is_pre_existing"]:
                compound_name = additive.get("compound", additive.get("name", ""))
                pre_existing_values[compound_name] = resolved["dose_text"]
            else:
                other_additives.append(resolved)

        # Build additive 1 and additive 2 columns
        additive1_dose = "NA"
        additive1_stock = "NA"
        additive2_dose = ""
        additive2_stock = ""

        if other_additives:
            first = other_additives[0]
            additive1_dose = first["dose_text"] if first["dose_text"] else "NA"
            additive1_stock = first["stock_prep"] if first["stock_prep"] else "NA"
            if len(other_additives) > 1:
                second = other_additives[1]
                additive2_dose = second["dose_text"] if second["dose_text"] else ""
                additive2_stock = second["stock_prep"] if second["stock_prep"] else ""
        elif pre_existing_values:
            additive1_stock = "As normal"

        for rep in range(replicates):
            row = [str(bottle_num), sample_name]

            # Pre-existing compound columns
            for name in pre_existing_names:
                row.append(pre_existing_values.get(name, "NA"))

            # Additive 1
            row.append(additive1_dose)
            row.append(additive1_stock if rep == 0 else "")

            # Additive 2
            row.append(additive2_dose)
            row.append(additive2_stock if rep == 0 else "")

            # Trailing empty column
            row.append("")

            rows.append(row)
            bottle_num += 1

    # Write CSV
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        for row in rows:
            writer.writerow(row)

    return output_path
