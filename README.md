# Housing Prices, Credit Expansion, and the Middle Class

**Status:** Early-stage / notes and data collection in progress. The full analysis pipeline hasn't been built yet.

## Overview

This data analysis project explores credit-driven demand, structural affordability limits, and the "real" return on homeownership for the middle class.

## Working Notes & Questions

- **Bank lending power:** Banks appear to have significant control over housing prices through their willingness to lend. The more money banks are willing to lend to an individual, the more that buyer can afford to pay, which can push prices upward.
- **Unverified suspicion:** Price fixing or market manipulation is a possible factor, though there is no evidence collected to support that claim.
- **Sustainability & first-time buyers:** Constantly rising home prices create major barriers for first-time buyers. Indefinite price growth is unsustainable and will eventually have to stabilize or fall, particularly in areas with a surplus of land.
- **Store of wealth:** Homes are not a store of wealth for the middle class, and have never functioned as one.
- **Additional angle to investigate:** Compare the cost to build a new home against the sale price of a new home and mortgage/approval amounts over time.

## Core Thesis

As the middle class grows in size and income, housing prices rise (all else equal). When the middle class becomes saturated, housing prices reach a ceiling.

I will also test for **pro-cyclical lending**—banks loosening credit standards during booms (inflating prices) and tightening during busts.

## Testable Hypotheses

All else equal:

1. Periods where the lower class shrinks rapidly (expanding the middle class) should show **strong positive** home price growth.
2. Periods where the middle class shrinks rapidly (expanding the lower class) should show **strong negative** home price growth.
3. Periods where the middle class stays constant should show **flat** home price growth.
4. A period where the middle class stays constant after a period of rapid growth should show **flat** home price growth.

### Alternative Explanations

If home prices continue climbing sharply during decades when the middle-class share is flat or shrinking (as seen in parts of the U.S. since 2000), then another factor—such as credit expansion, falling interest rates, investor demand, or supply constraints—is driving prices past the middle-class ceiling.

## Current Project Files

- `import_data.py` — Data loading, regression, and plotting script (loads Census income-distribution tables and FRED housing, macro, income, and mortgage series).
- `h01ar.xlsx`, `h02ar.csv`, `h02ar.xlsx` — Household income data files.
- `MEHOINUSA672N.csv` — FRED Real Median Household Income in the United States (annual, 1984–2025, 2025 C-CPI-U dollars).
- `MEHOINUSA646N.csv` — FRED Nominal Median Household Income in the United States (annual, 1984–2025, current dollars).
- `RCMFLOORIGLOANSIZEPCT50.csv` — FRED Large Bank Consumer Mortgage Originations: Original Loan Size, 50th Percentile (quarterly, Q3 2012–Q2 2026, U.S. dollars; FR Y-14M).
- `baby_boom.pdf` — Mankiw & Weil (1989).
- `BabyBoomsAndAssetBooms_Demographic_preview.pdf` — Demographic preview paper.
- `Demographic Shifts, Macroprudential Lee.pdf` — Lee (2023).
- `Income inequality and house prices across US states.pdf` — Berisha (2021).

## Recent Updates (2026-12-28)

- **Added income and mortgage-loan datasets:** Located and downloaded `MEHOINUSA672N.csv`, `MEHOINUSA646N.csv`, and `RCMFLOORIGLOANSIZEPCT50.csv` from FRED. Also noted longer-history alternatives for future expansion (Census Historical Income Table H-5, FHFA NMDB, and CFPB HMDA loan-level data for separating approvals from originations).
- **Updated `import_data.py` loaders:** Added `import_MEHOINUSA672N()`, `import_MEHOINUSA646N()`, and `import_RCMFLOORIGLOANSIZEPCT50()` following the script's SRP and NumPy docstring conventions. Each returns `year` plus year-over-year level and percent changes; `RCMFLOORIGLOANSIZEPCT50` is averaged from quarterly observations to calendar years.
- **Updated `plot_housing_and_shift_regimes()` and `__main__`:** Left-merged all three series on `year` (preserving pre-1984 and pre-2012 housing data) and plotted them on the right USD axis (`ax2`) alongside `MSPUS` (`MEHOINUSA672N` solid teal, `MEHOINUSA646N` dashed magenta, `RCMFLOORIGLOANSIZEPCT50` dash-dot brown), updating the legend (`ncol=3`) and title.
- **Added loan-size regression models (with Newey-West HAC, `maxlags=2`):**
  - `prepare_wpusi_loan_dataset()` and `regression_with_wpusi_and_loan()` extend the `INCOME SHIFTS + WPUSI012011 (NO HOUST1F)` OLS model by adding `diff_RCMFLOORIGLOANSIZEPCT50`.
  - `regression_mspus_onto_loan()` runs a bivariate OLS regression of annual `MSPUS` onto `RCMFLOORIGLOANSIZEPCT50` (`MSPUS ~ RCMFLOORIGLOANSIZEPCT50`; swapped so `MSPUS` is the dependent variable and loan size is the independent variable).
  - `regression_loan_onto_houst1f()` runs a bivariate OLS regression of annual `RCMFLOORIGLOANSIZEPCT50` (dependent) onto `HOUST1F` (independent).
- **Saved regression summary PNGs:** Added `save_regression_summary_png()` to render `statsmodels` summary tables as monospace PNGs (`reg_wpusi_only_hac.png`, `reg_mspus_loan_hac.png`, and `reg_loan_houst1f_hac.png`).
- **Caveats to keep in mind:**
  - `MEHOINUSA672N` is in **real 2025 C-CPI-U dollars**, whereas `MSPUS` and `MEHOINUSA646N` are in **nominal dollars**, so comparing them directly on the same axis mixes adjusted and unadjusted series.
  - `RCMFLOORIGLOANSIZEPCT50` covers **originated** (closed) first-lien loans at large FR Y-14M banks rather than all lenders or unclosed approvals, and has partial years at both ends (`2012`: Q3–Q4; `2026`: Q1–Q2).
  - Adding `RCMFLOORIGLOANSIZEPCT50` sharply shrinks the annual sample (diffs begin in `2013`), leaving few degrees of freedom in the multivariate model; home prices and loan sizes also move together (simultaneity), and level regressions on upward-trending dollar series risk spurious high $R^2$ (quarterly data or year-over-year diffs are useful follow-up checks).

## Visualization

![New Home Sales (HSN1F), Single-Family Starts (HOUST1F), Prices (MSPUS), Median Household Income (Real & Nominal), and Median Originated Mortgage with Income Shift Pattern Signals](housing_shift_regimes.png)

### Regression Results (Newey-West HAC, `maxlags=2`)

![INCOME SHIFTS + WPUSI012011 (NO HOUST1F) Newey-West HAC Regression Results](reg_wpusi_only_hac.png)

![MSPUS ~ RCMFLOORIGLOANSIZEPCT50 Newey-West HAC Regression Results](reg_mspus_loan_hac.png)

![RCMFLOORIGLOANSIZEPCT50 ~ HOUST1F Newey-West HAC Regression Results](reg_loan_houst1f_hac.png)

## Sources

- **Mankiw & Weil (1989)** — *"The Baby Boom, the Baby Bust, and the Housing Market"* (the classic paper behind the demographic demand-saturation hypothesis).
- **Lee, J. (2023)** — *"Demographic Shifts, Macroprudential Policies, and House Prices"* (*International Journal of Central Banking*).
- **Berisha, E. (2021)** — *"Income Inequality and House Prices Across U.S. States"*.
