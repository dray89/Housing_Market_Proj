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

- `import_data.py` — Starter script loading `h02ar.csv` (share of aggregate income received by household income quintile) with `pandas`.
- `h01ar.xlsx`, `h02ar.csv`, `h02ar.xlsx` — Household income data files.
- `baby_boom.pdf` — Mankiw & Weil (1989).
- `BabyBoomsAndAssetBooms_Demographic_preview.pdf` — Demographic preview paper.
- `Demographic Shifts, Macroprudential Lee.pdf` — Lee (2023).
- `Income inequality and house prices across US states.pdf` — Berisha (2021).

## Sources

- **Mankiw & Weil (1989)** — *"The Baby Boom, the Baby Bust, and the Housing Market"* (the classic paper behind the demographic demand-saturation hypothesis).
- **Lee, J. (2023)** — *"Demographic Shifts, Macroprudential Policies, and House Prices"* (*International Journal of Central Banking*).
- **Berisha, E. (2021)** — *"Income Inequality and House Prices Across U.S. States"*.
