# Plan Experiment

You are helping a lab scientist plan an in vitro rumen fermentation experiment. Walk them through each step below, one at a time. Be friendly and clear — explain choices but don't overwhelm with detail.

## Before Starting

Pull the latest changes and activate the Python environment:
```bash
cd ~/Projects/In\ vitro\ Planning
git pull origin main
source .venv/bin/activate
```
If `git pull` shows merge conflicts, ask the user to check with Daniel. If the venv doesn't exist, create it: `python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt`

## Step 1: Which Project?

Ask: "Which project is this experiment for?"

Present these options:
- **AB03** — Methane inhibition. Testing compounds that reduce methane production, often paired with AB01 or AB02 as the primary inhibitor. Focus on electron shuttles, WLP cofactors, and acetogenesis recovery.
- **AB04** — Nitrogen/Protein. Testing compounds that modulate nitrogen metabolism, reduce ammonia, or shift protein degradation. Focus on protease inhibitors, anti-protozoals, ionophores.
- **Other** — A new project or exploratory screen. Ask them to describe the goal.

Based on their answer, note the default control molecule:
- AB03/AB04: **AB02** is the standard control (4 mg/L, 60 µL DMSO aliquot, 20 mg in 5 mL DMSO stock)
- Other: Ask if they want a control molecule

## Step 2: What Molecules?

Ask: "What molecules do you want to test this week?"

When they answer:
1. **Match against `compounds.yaml`** — look up each molecule. Show the match: name, MW, solvent, any notes.
2. **If a molecule is NOT in the library**, ask for:
   - Full chemical name and CAS number
   - Molecular weight (weighing MW if salt form)
   - Solvent (H₂O, DMSO, 0.1N NaOH, or other)
   - Add it to `compounds.yaml` before proceeding
3. **Confirm the list** before moving on.

## Step 3: Suggest Concentrations

For each molecule, suggest concentrations using these rules:

### Try Airtable First (if connected)
Search the Treatment Summary tables for prior results:
- VFA Airtable base: `appflDkmC1beAJRvO`, table: Treatment Summary
- Gas Airtable base: `appSwI8b8IFXEVGUx`, table: Treatment Summary
- Search the Molecule 1, Molecule 2, Molecule 3 fields for each compound name
- If found, show: "This molecule was tested at [dose] — result was [effect on CH4/VFA]"
- Suggest: repeat effective doses, or bracket around them for dose-response

If Airtable is NOT connected, say: "I don't have access to previous experiment results. I'm suggesting concentrations based on compound properties. You can connect Airtable later for historical lookups — see SETUP.md."

### Hard-Coded Rules (always apply)
- **DMSO-soluble compounds**: Start range 10–50 µM. Aliquot MUST be ≤ 60 µL (DMSO is biologically active above this — it caused ~18% CH4 decrease at 120 µL). Design stock concentration to deliver target dose in ≤ 60 µL from a 1–5 mL stock.
- **Water-soluble compounds**: Start range 0.5–10 mM. Standard aliquot 250–500 µL from a 5 mL stock.
- **NaOH-soluble compounds**: Follow the Rhein serial dilution pattern — master stock at max solubility (≤ 10 mg/mL for Rhein-like), dilute to working stocks. Min 250 µL aliquot.
- **Direct mass** (>10 mg per bottle): Weigh directly rather than making a stock. Note this clearly.
- **Flag issues**: If the target dose requires >60 µL DMSO, or exceeds known solubility, flag it and suggest alternatives.

Present a table:
| Molecule | Suggested Dose | Solvent | Aliquot (µL) | Stock Volume (mL) | Notes |
|----------|---------------|---------|--------------|-------------------|-------|

Ask: "Do these concentrations work? Want to adjust any?"

## Step 4: How Many Systems?

Ask: "How many fermentation systems do you need?"

Explain:
- **1 system** = up to 26 bottles (13 treatments × 2 replicates)
- **2 systems** = up to 52 bottles total (26 + 26, or 26 + 18)
- Each system gets its own YAML config and CSV

If they have more treatments than fit in one system, help split logically (e.g., by solvent, by mechanism).

Also ask:
- **Rumen fluid preparation**: Filtered or unfiltered? (Filtered = strain through cheesecloth; Unfiltered = as-is)
- **RF:buffer ratio**: Default is 1:4 for filtered, ask to confirm

## Step 5: Design Treatment List

Build the treatment list automatically. Always include:

**Standard controls** (adjust based on project):
1. **Blank** (only if using filtered RF) — no substrate, no additives
2. **TMR** — substrate only, no additives. If DMSO is used elsewhere in this system, add DMSO vehicle (60 µL) to TMR too.
3. **Vehicle control** — only if a non-standard vehicle is used (e.g., NaOH). Match volume to treatment aliquots.
4. **AB02 control** — AB02 alone at standard dose (if this is an AB03/AB04 experiment)

**Test treatments**: Based on Steps 2–3. For combination experiments (molecule + AB02), include both the molecule alone AND molecule + AB02 if bottle count allows.

Present the full treatment list:
| # | Treatment Name | Additives | Aliquot | Stock Prep |
|---|---------------|-----------|---------|------------|

Show total bottle count: `treatments × 2 replicates = X bottles`

If >26 bottles for a single system, suggest how to split.

Ask: "Does this treatment list look right?"

## Step 6: Generate Everything

Once approved:

1. **Create dated folder**: `DD-MM-YYYY/` in the project root (use today's date unless they specify otherwise)
2. **Write YAML configs**: One per system, named `DDMMYY_system1.yaml`, `DDMMYY_system2.yaml`
   - Follow the format in existing YAML files (see `16-03-2026/` for recent examples)
   - Include comments explaining the experiment design at the top
   - Set `output_name` to a descriptive name like `"DD-MM-YYYY Project Name"`
3. **Run the generator**:
   ```bash
   source .venv/bin/activate && python3 generate.py DD-MM-YYYY/DDMMYY_system1.yaml DD-MM-YYYY/DDMMYY_system2.yaml
   ```
   This produces: lab planning CSVs + SciSpot compound/bottle CSVs
4. **Show the generated CSV** to the user for a final check

## Step 7: Save and Share

After generation:

1. **Commit to git**:
   ```bash
   git add DD-MM-YYYY/
   git add compounds.yaml  # if new compounds were added
   git commit -m "experiment: DD-MM-YYYY [brief description]"
   ```
2. **Push to GitHub** so the team can see it:
   ```bash
   git push origin main
   ```
3. Tell the user: "Your experiment is planned and pushed to GitHub. Daniel can see it at https://github.com/dneef-ai/in-vitro-planning"

## Recovery: If Something Goes Wrong

If `generate.py` fails:
- Read the error message carefully
- Common issues:
  - `ModuleNotFoundError: No module named 'yaml'` → venv not activated. Run `source .venv/bin/activate` first.
  - `KeyError: 'compound_name'` → compound not in `compounds.yaml`. Add it and re-run.
  - YAML indentation errors → check that all lines use spaces (not tabs) and nested items are indented consistently
  - Missing required field → check existing YAML files in `16-03-2026/` for the correct format
- Fix the YAML and re-run — don't edit the CSVs directly

If the user wants to change something after generation:
- Edit the YAML config
- Re-run `source .venv/bin/activate && python3 generate.py` on the changed file
- Commit + push the update
