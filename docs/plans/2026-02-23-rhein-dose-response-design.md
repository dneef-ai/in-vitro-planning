# Rhein Dose-Response ± AB01/AB02 — Design Document
**Date:** 2026-02-23
**Experiment type:** In vitro rumen fermentation (2 systems)

---

## Background

The Feb 16 experiment established that Rhein 75 µM + AB01 (full dose) gives the best VFA recovery seen to date (-4.7% vs TMR, record propionate at 42.6 mmol/L), with a clear dose-linear propionate increase from 25 → 75 µM. This experiment extends that dose-response upward (100, 125 µM) and introduces AB02 (pyromellitic diimide) as a second methane inhibitor for parallel comparison.

---

## System 1 — 26 bottles

**Purpose:** Extend Rhein dose-response with AB01 (full dose) from 75 µM up to 125 µM; also capture standalone Rhein effect at all doses.

| # | Treatment | AB01 | Additive 1 (Rhein) |
|---|---|---|---|
| 1–2 | Blank | — | 250 µl 0.1N NaOH |
| 3–4 | TMR | — | 250 µl 0.1N NaOH |
| 5–6 | AB01 | 60 µl | 250 µl 0.1N NaOH |
| 7–8 | Rhein 25 µM | — | 250 µl |
| 9–10 | Rhein 50 µM | — | 250 µl |
| 11–12 | Rhein 75 µM | — | 250 µl |
| 13–14 | Rhein 100 µM | — | 250 µl |
| 15–16 | Rhein 125 µM | — | 250 µl |
| 17–18 | AB01 + Rhein 25 µM | 60 µl | 250 µl |
| 19–20 | AB01 + Rhein 50 µM | 60 µl | 250 µl |
| 21–22 | AB01 + Rhein 75 µM | 60 µl | 250 µl |
| 23–24 | AB01 + Rhein 100 µM | 60 µl | 250 µl |
| 25–26 | AB01 + Rhein 125 µM | 60 µl | 250 µl |

**NaOH equalization:** Blank, TMR, and AB01 treatments receive 250 µl plain 0.1N NaOH to match the volume added with Rhein stocks.

---

## System 2 — 18 bottles

**Purpose:** Assess whether Rhein rescues VFA production in the presence of AB02 (pyromellitic diimide, 4 mg/L); compare to standalone Rhein effect.
**In vivo dose basis for AB02:** 50 mg/kg DM feed → ~4 mg/L in rumen (~10 mg/kg DM equivalent at the tested 4 mg/L).

| # | Treatment | Additive 1 (NaOH-based) | Additive 2 (DMSO-based) |
|---|---|---|---|
| 1–2 | TMR | 250 µl 0.1N NaOH | 60 µl DMSO |
| 3–4 | AB02 | 250 µl 0.1N NaOH | 60 µl AB02 stock |
| 5–6 | Rhein 25 µM | 250 µl Rhein stock | 60 µl DMSO |
| 7–8 | Rhein 50 µM | 250 µl Rhein stock | 60 µl DMSO |
| 9–10 | Rhein 75 µM | 250 µl Rhein stock | 60 µl DMSO |
| 11–12 | AB02 + Rhein 25 µM | 250 µl Rhein stock | 60 µl AB02 stock |
| 13–14 | AB02 + Rhein 50 µM | 250 µl Rhein stock | 60 µl AB02 stock |
| 15–16 | AB02 + Rhein 75 µM | 250 µl Rhein stock | 60 µl AB02 stock |
| 17–18 | AB02 + Rhein 100 µM | 250 µl Rhein stock | 60 µl AB02 stock |

**Vehicle equalization:** Every bottle receives 250 µl NaOH-based addition (Rhein stock or plain NaOH) and 60 µl DMSO-based addition (AB02 stock or plain DMSO).

---

## Stock Preparation

### AB02 — DMSO stock
- **Weigh:** 20 mg AB02 into 5 mL DMSO → 4 mg/mL stock
- **Add:** 60 µl per bottle → 4 mg/L final concentration
- This stock is shared across both systems (System 2 only).

### Rhein — Serial dilution from single master stock

**Weigh once: 70 mg Rhein into 7 mL 0.1N NaOH → 10 mg/mL master stock**

| Working stock | Final conc. | Volume | Master | 0.1N NaOH | Used in |
|---|---|---|---|---|---|
| 25 µM | 1.71 mg/mL | 3 mL | 511 µl | 2,489 µl | S1 + S2 |
| 50 µM | 3.41 mg/mL | 3 mL | 1,023 µl | 1,977 µl | S1 + S2 |
| 75 µM | 5.12 mg/mL | 3 mL | 1,535 µl | 1,465 µl | S1 + S2 |
| 100 µM | 6.82 mg/mL | 2 mL | 1,364 µl | 636 µl | S1 + S2 |
| 125 µM | 8.53 mg/mL | 2 mL | 1,705 µl | 295 µl | S1 only |

All working stocks are within the 10 mg/mL solubility limit of Rhein in 0.1N NaOH.
Add 250 µl of the appropriate working stock per bottle.
The stock prep masses shown in the CSV (e.g., "5.1 mg in 3 mL 0.1N NaOH") are the mass equivalents for each working stock — make them via the serial dilution above, not by individual weighing.

---

## Files

| File | Description |
|---|---|
| `23-02-2026/230226_system1.yaml` | System 1 config |
| `23-02-2026/230226_system2.yaml` | System 2 config |
| `23-02-2026/23-02-2026 Rhein.csv` | System 1 lab sheet |
| `23-02-2026/23-02-2026 AB02.csv` | System 2 lab sheet |

Generate CSVs: `python3 generate.py 23-02-2026/230226_system1.yaml`
