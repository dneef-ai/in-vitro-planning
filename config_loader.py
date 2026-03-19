"""YAML config loading, validation, and merging with compound library."""

import os
import yaml


def load_yaml(path):
    """Load a YAML file and return its contents as a dict."""
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_compounds_library(config_dir=None):
    """Load the compounds.yaml library file.

    Searches in the config directory, then the script directory.
    """
    search_dirs = []
    if config_dir:
        search_dirs.append(config_dir)
    search_dirs.append(os.path.dirname(os.path.abspath(__file__)))

    for d in search_dirs:
        path = os.path.join(d, "compounds.yaml")
        if os.path.exists(path):
            return load_yaml(path)
    return {}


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


def load_config(config_path):
    """Load experiment config, merge with compound library, validate, and return processed data.

    Returns a dict with keys:
        - experiment: experiment metadata (date, etc.)
        - defaults: default values (bottle_volume_mL, replicates)
        - compounds: merged compound definitions
        - treatments: list of processed treatment dicts
    """
    config = load_yaml(config_path)
    config_dir = os.path.dirname(os.path.abspath(config_path))

    # Load compound library
    library = load_compounds_library(config_dir)

    # Load bottle numbers
    bottle_numbers = load_bottle_numbers(config_dir)

    # Extract sections with defaults
    experiment = config.get("experiment", {})
    defaults = config.get("defaults", {})
    defaults.setdefault("bottle_volume_mL", 60)
    defaults.setdefault("replicates", 2)

    # Merge compounds: library first, then config overrides
    compounds = dict(library)
    for name, props in config.get("compounds", {}).items():
        if name in compounds:
            compounds[name].update(props)
        else:
            compounds[name] = props

    # Resolve bottle numbers for this system
    system = experiment.get("system")
    system_bottles = bottle_numbers.get(system, []) if system else []

    # Process treatments
    treatments = []
    for t in config.get("treatments", []):
        treatment = process_treatment(t, compounds, defaults)
        treatments.append(treatment)

    return {
        "experiment": experiment,
        "defaults": defaults,
        "compounds": compounds,
        "treatments": treatments,
        "bottle_numbers": system_bottles,
    }


def process_treatment(treatment_cfg, compounds, defaults):
    """Process a single treatment entry, resolving compound references and applying defaults."""
    treatment = {
        "name": treatment_cfg["name"],
        "replicates": treatment_cfg.get("replicates", defaults["replicates"]),
        "additives": [],
    }

    for additive_cfg in treatment_cfg.get("additives", []):
        additive = process_additive(additive_cfg, compounds, defaults)
        treatment["additives"].append(additive)

    return treatment


def process_additive(additive_cfg, compounds, defaults):
    """Process a single additive entry, merging compound library data."""
    additive = dict(additive_cfg)

    # If referencing a compound from the library, merge its properties
    compound_ref = additive.get("compound")
    if compound_ref and compound_ref in compounds:
        compound_data = dict(compounds[compound_ref])
        # Additive config overrides compound library
        for key, value in additive.items():
            compound_data[key] = value
        additive = compound_data

    # Apply defaults
    additive.setdefault("bottle_volume_mL", defaults["bottle_volume_mL"])

    return additive
