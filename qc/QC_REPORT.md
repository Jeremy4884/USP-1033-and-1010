# Quality Control Report: USP <1033> Interactive Course

**Target deliverables:** `index.html` (English) and `index_th.html` (Thai with formula decoders & lab examples), designed per `DESIGN.md` ("Potency Ledger")
**Authoritative source:** `C:\Agentic AI\Method Validation\Guideline\USP-NF 〈1033〉 Biological Assay Validation.pdf` (DOI `10.31003/USPNF_M912_01_01`, Currently Official on 18-Oct-2026)

## 1. Automated Verification Summary

| QC Layer | Script | Targets Verified | Result |
| :--- | :--- | :--- | :--- |
| Independent Python reference vs. USP printed tables | `qc/qc_reference.py` | 88 USP-printed numbers (Tables 1, 3, 5, 6, 7, 8, Section 2.7/3 constants) | **88 / 88 PASS** |
| Browser JS statistics engine (`<script id="engine">`) vs. USP & Python reference | `qc/qc_engine.mjs` | `index.html` & `index_th.html` (134 numerical & precision checks each) | **134 / 134 PASS (EN & TH)** |
| Static HTML/JS syntax, copy hygiene & offline self-containment | `qc/qc_static.mjs` | `index.html` & `index_th.html` (29 checks each: parsing, zero em dashes/emojis/curly quotes/AI slop/external URLs, DOM ID integrity, all 10 modules) | **29 / 29 PASS (EN & TH)** |
| Headless Edge DOM execution, control wiring, rendered USP values & overflow | `qc/qc_selftest.py` | `index.html` & `index_th.html` (76 controls exercised each including the 5 interactive formula motion explainers, 19 rendered USP DOM assertions, desktop 1440px & mobile 420px overflow) | **PASS on both EN & TH (0 JS errors, 0 dead controls, 0px desktop/mobile overflow, 19 / 19 rendered USP values PASS)** |

## 2. Numerical Audit Notes (USP <1033> Rounding & Conventions)

1. **Sample size formula (Section 2.7 & Section 3):** USP evaluates $n \ge (t_{\alpha,\text{df}} + t_{\beta/2,\text{df}})^2 \hat{\sigma}_{\text{IP}}^2 / \theta^2$ at $\alpha = \beta = 0.05$, $\text{df} = 7$ ($t_{0.05,7} = 1.89$, $t_{0.025,7} = 2.36$) and prints `≈ 8 runs`. Exact evaluation gives `8.66` (using $\hat{\sigma}_{\text{IP}} = 0.076$, $\theta = 0.11$) and `8.37` (using $\ln(1.08)$ and $\ln(1.12)$; `8.33` with USP's rounded $t$-values), while strict iterative solving ($n \ge \text{RHS}(n-1)$) yields `9 runs`. Both values (`8.37` at $\text{df} = 7$ and `9 runs` iteratively) are displayed alongside an explicit QC note in Module 6.
2. **Table 1 vs. Table 4 (Level 1.00 run 3):** In USP Table 4 at level `1.00`, Lot 1 / Analyst 2 / Run 1 has duplicate potencies `1.1527` and `1.1074`, whose geometric mean is `1.12982` (`1.1298`). USP Table 1 prints `1.1299` (a `0.0001` rounding difference). Computing directly from Table 4 reproduces the printed summary values (`GM = 1.0497`, `RB = 4.97%`, `SD = 0.0715`, `%GCV = 7.4%`, `90% CI = (0.06%, 10.12%)` matching Table 7).
3. **Table 3 `P(OOS)` for IP 20% / RB 20%:** Unrounded `Cpm = 0.5431` gives `2 * Phi(-3 * 0.5431) = 10.32%`; rounding `Cpm` to `0.54` first gives `2 * Phi(-3 * 0.54) = 10.52%`, matching USP's printed `10.5%`. For IP 8% / RB 12%, both unrounded and rounded give `Cpm = 0.94`, `P(OOS) = 0.48%`.
4. **Table 9 REML variance components:** Clearly labeled as USP Table 9 REML estimates (quoted from the chapter rather than approximated via one-way ANOVA).
5. **Illustrative datasets:** Hero 4PL curves, Module 4 log-normal histogram (4,000 seeded draws), Module 7 OLS slope reference, and Module 9 SPC chart are explicitly labeled as illustrative/simulated so they cannot be confused with compendial data.

## 3. Defects Found During Visual & Browser QC (and Fixed)

1. **Mobile horizontal overflow at 420px:** CSS Grid tracks (`1fr`) expanded past viewport width due to wide tables and `white-space: nowrap` formulas. Fixed with `minmax(0, 1fr)`, `min-width: 0` on grid items, `overflow-x: auto` table wrappers, `width: 100%; height: auto` on SVGs, and wrapping `.formula` blocks. Re-verified at `0px` overflow on both `1440px` and `420px`.
2. **Clipped Cpm formula box on desktop:** `.formula` had `white-space: nowrap`, clipping `P(OOS)` on the right. Fixed by wrapping onto two clean lines.
3. **SVG label overlaps:**
   - Hero SVG `"Standard"` label overlapped the Standard curve; repositioned cleanly to the right.
   - Module 3 DOE cube `"Reagent lot 1 -> 2 (depth)"` overlapped node `8`; shifted cube vertically down.
   - Module 4 histogram `"GM = 1.00"` overlapped the central bar; increased top headroom.
   - Module 8 format chart right-side `n=` labels sat near the viewBox right edge; shortened x-axis range to `392px`.
4. **Table header alignment:** Added right-alignment (`class="n"`) to numeric headers in DOE tables and Table 1, and centered headers (`class="heat"`) over Table 8 heatmap cells.
5. **Module 7 scatter animation & Module 9 initial SPC chart:** Replaced SVG CSS opacity/transform fade-in with deterministic `tween()` position animation so all 80 observations render reliably at full opacity, and pre-populated 15 in-control baseline SPC observations (seed `1033`, max $|z| = 1.56$, max run $= 4$) so the chart starts in-control before user-triggered shifts.
6. **Self-test determinism:** Reset `localStorage` quiz state at the start of `?selftest=1` so repeated runs never stall on already-answered quiz buttons.

## 4. Re-running QC

From `qc/`:

```powershell
python qc_reference.py
node qc_engine.mjs
node qc_static.mjs
python qc_selftest.py
```

Every script exits `0` on pass and non-zero on any mismatch, JS error, dead control, or layout overflow.
