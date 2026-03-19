"""Core calculation functions for in vitro fermentation experiment planning."""


def um_to_mg_l(target_uM, mw):
    """Convert µM concentration to mg/L.

    mg_L = µM × MW / 1000
    """
    return target_uM * mw / 1000


def calc_direct_mass(target_mg_L, bottle_volume_mL):
    """Calculate mass in mg to add directly to bottle.

    mass_mg = target_mg_L × bottle_volume_L
    """
    return target_mg_L * (bottle_volume_mL / 1000)


def calc_stock_mass(target_mg_L, bottle_volume_mL, aliquot_uL, stock_volume_mL):
    """Calculate mass in mg to dissolve in stock solution.

    Simplified: mass_mg = target_mg_L × bottle_volume_mL / aliquot_uL × stock_volume_mL
    """
    return target_mg_L * bottle_volume_mL / aliquot_uL * stock_volume_mL


def round_mass(mass_mg):
    """Round mass for display: to 1 decimal place, show as integer if .0."""
    rounded = round(mass_mg, 1)
    if rounded == int(rounded):
        return int(rounded)
    return rounded


def format_mass(mass_mg):
    """Format mass value for display."""
    return f"{round_mass(mass_mg)} mg"


def format_stock_instruction(mass_mg, stock_volume_mL, solvent):
    """Format stock preparation instruction string.

    e.g., '27.6 mg in 10 mL H₂O' or '40 mg in 5 ml DMSO'
    """
    mass = round_mass(mass_mg)
    vol = int(stock_volume_mL) if stock_volume_mL == int(stock_volume_mL) else stock_volume_mL
    return f"{mass} mg in {vol} mL {solvent}"


def format_volume(volume_uL):
    """Format volume for display, e.g., '300 µl' or '30 µl'."""
    vol = int(volume_uL) if volume_uL == int(volume_uL) else volume_uL
    return f"{vol} µl"


def format_pre_existing_column(volume_uL, stock_concentration):
    """Format pre-existing compound column entry, e.g., '60 µl of 1 mg/ml'."""
    if volume_uL is None:
        return "NA"
    vol = int(volume_uL) if volume_uL == int(volume_uL) else volume_uL
    return f"{vol} µl of {stock_concentration}"


def format_concentration_suffix(target_uM=None, target_mg_L=None):
    """Format the concentration suffix for sample names.

    e.g., '(50 µM, 13.82 mg/L)' or '(500 mg/L)' or '(0.9 mg/L)'
    """
    if target_uM is not None and target_mg_L is not None:
        um_str = int(target_uM) if target_uM == int(target_uM) else target_uM
        # Format mg/L: remove trailing zeros but keep meaningful decimals
        mg_l_str = f"{target_mg_L:.2f}"
        # Remove trailing zeros: 11.40 -> 11.4, 22.00 -> 22
        mg_l_str = mg_l_str.rstrip("0").rstrip(".")
        return f"({um_str} µM, {mg_l_str} mg/L)"
    elif target_mg_L is not None:
        if target_mg_L == int(target_mg_L):
            return f"({int(target_mg_L)} mg/L)"
        else:
            return f"({target_mg_L} mg/L)"
    return ""
