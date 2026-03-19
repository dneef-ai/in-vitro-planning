# AB03 Companion Rescreen — Design Document
**Date:** 2026-03-09
**Experiment type:** In vitro rumen fermentation (1 system, strained RF)

---

## Background

This experiment rescreens a diverse panel of AB03 companion candidates using only existing stock solutions (no weighing). It combines:
- **Quinone electron shuttles** (chrysophanol, plumbagin) — structurally related to Rhein
- **Anti-protozoal** (oryzalin) — first test in combination with AB01
- **Cofactor** (coenzyme B12) — supports reductive acetogenesis
- **Dehydrogenase enzymes** (GLDH, LDH, ADH, alanine DH, malic DH) — potential H2 sinks

Key gap filled: **Chrysophanol + AB01** has never been tested despite chrysophanol being structurally very close to Rhein (both anthraquinones from rhubarb). Chrysophanol standalone (25 µM, Feb 2) showed 24.6% CH4 decrease, comparable to Rhein 25 µM (26.6%).

All compounds tested with AB01 full dose to assess VFA recovery and H2 sink potential.

---

## System 1 — 26 bottles

| # | Treatment | AB01 | Additive | Stock | Vol/bottle |
|---|-----------|------|----------|-------|------------|
| 1–2 | Blank | — | — | — | — |
| 3–4 | TMR | — | — | — | — |
| 5–6 | AB01 | 60 µL | — | — | — |
| 7–8 | AB01 + DMSO | 60 µL | DMSO vehicle | — | 60 µL |
| 9–10 | AB01 + Chrysophanol 12.5 µM | 60 µL | DMSO stock | 3.18 mg/mL | 60 µL |
| 11–12 | AB01 + Plumbagin 100 µM | 60 µL | DMSO stock | 37.64 mg/mL | 30 µL |
| 13–14 | AB01 + Oryzalin 50 µM | 60 µL | DMSO stock | 17.32 mg/mL | 60 µL |
| 15–16 | AB01 + Coenzyme B12 10 µM | 60 µL | H₂O stock | 3.79 mg/mL | 250 µL |
| 17–18 | AB01 + GLDH 5 U | 60 µL | H₂O stock | 5 mg/mL | 33 µL |
| 19–20 | AB01 + LDH | 60 µL | H₂O stock | 1 mg/mL | 1 mL |
| 21–22 | AB01 + ADH | 60 µL | H₂O stock | 1 mg/mL | 1 mL |
| 23–24 | AB01 + Alanine DH 5 U | 60 µL | H₂O stock | 5 mg/mL | 66 µL |
| 25–26 | AB01 + Malic DH 5 U | 60 µL | H₂O stock | 5 mg/mL | 100 µL |

**DMSO limit: max 60 µL per bottle** (DMSO is biologically active). Chrysophanol reduced from 25 µM to 12.5 µM to stay within 60 µL DMSO. No blanket solvent equalization.

---

## Stock Solutions — All Existing

### Small molecules

| Compound | CAS | Stock conc | Solvent | Aliquot | Source experiment |
|----------|-----|-----------|---------|---------|-------------------|
| Chrysophanol | 481-74-3 | 3.18 mg/mL | DMSO | 60 µL (→12.5 µM) | Feb 2, 2026 |
| Plumbagin | 481-42-5 | 37.64 mg/mL | DMSO | 30 µL | Feb 9, 2026 |
| Oryzalin | 19044-88-3 | 17.32 mg/mL | DMSO | 60 µL | Mar 2, 2026 |
| Coenzyme B12 | 13870-90-1 | 3.79 mg/mL | H₂O | 250 µL | Mar 2, 2026 |

### Enzymes

| Enzyme | CAS | Stock conc | Vol/bottle | Total needed | Available |
|--------|-----|-----------|------------|-------------|-----------|
| Glutamate DH | 9001-46-1 | 5 mg/mL | 33 µL | 66 µL | ~2 mL |
| L-Lactate DH | 9001-60-9 | 1 mg/mL | 1 mL | 2 mL | ~2 mL (exact) |
| Alcohol DH | 9031-72-5 | 1 mg/mL | 1 mL | 2 mL | ~2 mL (exact) |
| Alanine DH | 9029-06-5 | 5 mg/mL | 66 µL | 132 µL | ~2 mL |
| Malic DH | 9001-64-3 | 5 mg/mL | 100 µL | 200 µL | ~2 mL |

**Note:** ADH originally tested at 2 mL/bottle (Dec 16) — reduced to 1 mL to fit available stock.

---

## Previous Results Summary

| Compound | Previous test | Dose | CH4↓ | H2↓ vs AB01 |
|----------|--------------|------|------|-------------|
| Chrysophanol (standalone) | Feb 2 | 25 µM | 24.6% | N/A (no AB01) |
| Plumbagin + AB01 half | Feb 9 | 100 µM | 94.5% | 5% |
| GLDH + AB01 | Jan 26 | 5 U | 100% | 16% |
| GLDH + 2-KG + AB01 | Jan 19 | 5 U + 5 mM | 99.6% | **35%** |
| LDH + AB01 | Dec 4 | 30 U | 98.8% | **30%** |
| ADH + AB01 | Dec 16 | 300 U | 98.5% | 13% |
| Alanine DH + AB01 | Jan 26 | 5 U | 99.3% | 1% |
| Malic DH + OAA + AB01 | Jan 19 | 5 U + 5 mM | 100% | 13% |

---

## RF Preparation

~350 mL strained rumen fluid + 1400 mL buffer for 26 bottles.

---

## Files

| File | Description |
|------|-------------|
| `09-03-2026/090326_system1.yaml` | System 1 config |
| `09-03-2026/09-03-2026 AB03 Companion Rescreen.csv` | Lab sheet |
| `09-03-2026/09-03-2026_system1_scispot_compounds.csv` | SciSpot compounds |
| `09-03-2026/09-03-2026_system1_scispot_bottles.csv` | SciSpot bottles |

Generate CSVs: `python3 generate.py 09-03-2026/090326_system1.yaml`
