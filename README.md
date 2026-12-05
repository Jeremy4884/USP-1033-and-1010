# USP `<1033>` & `<1010>` Interactive Learning Portal

## Live Web App (GitHub Pages)

- **Open Interactive Portal:** https://jeremy4884.github.io/USP-1033-and-1010/
- **Direct Links by Tab:**
  - **USP `<1033>` Biological Assay Validation (ภาษาไทย):** https://jeremy4884.github.io/USP-1033-and-1010/#1033-th
  - **USP `<1010>` Analytical Data & OOT Simulation:** https://jeremy4884.github.io/USP-1033-and-1010/#1010
  - **USP `<1033>` Biological Assay Validation (English):** https://jeremy4884.github.io/USP-1033-and-1010/#1033-en

Supports both desktop and mobile viewports.

## What Is Included

- **USP `<1033>` Biological Assay Validation (Thai & English)** — 10 interactive modules covering relative potency, parallelism, the Intermediate Precision variance decomposition machine, log transformation & `%GCV`, equivalence testing (TOST / 90% CI), `Cpm` & OOS risk, sample size, the full USP Table 4 worked example, routine assay format / Critical Fold Difference, SPC monitoring, and a 12-question knowledge check.
- **USP `<1010>` Analytical Data — Interpretation and Treatment** — interactive 5-scene simulation covering Accuracy/Precision, Dixon's Q outlier test, I-chart SPC control limits, TOST equivalence, and ASTM E29 rounding.

## Repository Structure

- `index.html` — Unified tabbed portal switching between **USP `<1033>` (ไทย)**, **USP `<1010>`**, and **USP `<1033>` (EN)**.
- `usp1033_th.html` — Standalone USP `<1033>` Thai interactive course.
- `usp1033_en.html` — Standalone USP `<1033>` English interactive course.
- `usp1010.html` — Standalone USP `<1010>` analytical data & OOT simulation.
- `DESIGN.md` — Potency Ledger design system specification for USP `<1033>`.
- `qc/QC_REPORT.md` — 4-layer automated verification report (88 USP table checks, 134 JS engine checks, static/copy hygiene, and headless browser self-tests).

## Running Locally

Open `index.html` directly in any modern browser (no build step or local server required).

## Re-running USP `<1033>` QC

```powershell
cd qc
python qc_reference.py
node qc_engine.mjs usp1033_th.html
node qc_engine.mjs usp1033_en.html
node qc_static.mjs usp1033_th.html
node qc_static.mjs usp1033_en.html
python qc_selftest.py usp1033_th.html
python qc_selftest.py usp1033_en.html
```
