#!/usr/bin/env python3
"""CLI entry point: python generate.py <config.yaml> [config2.yaml ...]

Generates old-style CSV per config, plus combined SciSpot CSVs across all configs.
"""

import sys
import os
from config_loader import load_config
from csv_writer import generate_csv
from scispot_writer import generate_compounds_csv, generate_bottles_csv


def _get_output_name(experiment_data):
    """Determine output name from experiment config."""
    output_name = experiment_data["experiment"].get("output_name")
    if not output_name:
        date = experiment_data["experiment"].get("date", "output")
        if "-" in str(date) and len(str(date)) == 10:
            parts = str(date).split("-")
            output_name = f"{parts[2]}-{parts[1]}-{parts[0]}"
        else:
            output_name = str(date)
    return output_name


def main():
    if len(sys.argv) < 2:
        print("Usage: python generate.py <config.yaml> [config2.yaml ...]", file=sys.stderr)
        sys.exit(1)

    config_paths = sys.argv[1:]
    for path in config_paths:
        if not os.path.exists(path):
            print(f"Error: config file not found: {path}", file=sys.stderr)
            sys.exit(1)

    # Load all configs
    all_data = []
    for config_path in config_paths:
        experiment_data = load_config(config_path)
        all_data.append(experiment_data)

        # Generate old-style CSV per config (unchanged)
        output_name = _get_output_name(experiment_data)
        output_dir = os.path.dirname(os.path.abspath(config_path))
        output_path = os.path.join(output_dir, f"{output_name}.csv")
        generate_csv(experiment_data, output_path)
        print(f"Generated: {output_path}")

    # Generate per-system SciSpot CSVs
    for config_path, experiment_data in zip(config_paths, all_data):
        output_dir = os.path.dirname(os.path.abspath(config_path))
        date = experiment_data["experiment"].get("date", "output")
        if "-" in str(date) and len(str(date)) == 10:
            parts = str(date).split("-")
            scispot_name = f"{parts[2]}-{parts[1]}-{parts[0]}"
        else:
            scispot_name = str(date)

        system = experiment_data["experiment"].get("system", "")
        prefix = f"{scispot_name}_{system}" if system else scispot_name

        compounds_path = os.path.join(output_dir, f"{prefix}_scispot_compounds.csv")
        generate_compounds_csv(experiment_data, compounds_path)
        print(f"Generated: {compounds_path}")

        bottles_path = os.path.join(output_dir, f"{prefix}_scispot_bottles.csv")
        generate_bottles_csv(experiment_data, bottles_path)
        print(f"Generated: {bottles_path}")


if __name__ == "__main__":
    main()
