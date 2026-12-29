"""Housing Market Analysis: Income Shifts, Mortgage Rates, and New-Home Prices.

Question:
    Tests whether shifts in the U.S. household income distribution—specifically
    a shrinking lower class alongside a growing middle class—drive annual changes
    in new single-family home prices, controlling for mortgage rates and supply.

Data & Method:
    Merges annual constant-dollar household income shares from Census Table H-17
    (with duplicate methodology-revision rows for 2013 and 2017 removed) with
    annual averages of FRED MSPUS, MORTGAGE30US, and HOUST1F. Uses OLS on
    year-over-year changes (n = 53-54) comparing a binary upgrade_year dummy
    against a continuous diff_lower_class * diff_middle_class interaction with
    same-year and 1-year lagged controls.

Key Findings & Caveats (Preliminary):
    - The lower x middle interaction stays negative and significant across
      specifications (-$10,150 to -$13,810, p < 0.05).
    - Adding HOUST1F lifts Adj. R-squared from 0.090 to 0.212; lagging
      MORTGAGE30US flips its coefficient from +$4,695 (p = 0.006) to -$608
      (p = 0.724), pointing to same-year inflation/boom simultaneity.
    - Home-price changes are still in nominal dollars, with positive
      autocorrelation (Durbin-Watson ~ 1.13-1.28) and heavy right skew.
    - Next steps: deflate MSPUS with CPIAUCSL, add inflation and M2SL growth
      controls, and switch to HAC standard errors.
"""
import pandas as pd 
import statsmodels.api as sm
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
from matplotlib.patches import Patch

def import_share_agg_income_received_by_household_income_quintile():
    Share_Agg_Income_Received_by_Household_Income_Quintile = pd.read_csv("h02ar.csv", header=0) 
    Share_Agg_Income_Received_by_Household_Income_Quintile.columns = Share_Agg_Income_Received_by_Household_Income_Quintile.columns.str.replace('\n', '_', regex=False)
   
    Share_Agg_Income_Received_by_Household_Income_Quintile.rename(
        columns={Share_Agg_Income_Received_by_Household_Income_Quintile.columns[1]: "number_households_thousands"},
        inplace=True
    )
    Share_Agg_Income_Received_by_Household_Income_Quintile.columns = (
        Share_Agg_Income_Received_by_Household_Income_Quintile.columns.str.lower()
    )

    Share_Agg_Income_Received_by_Household_Income_Quintile["middle_class"] = Share_Agg_Income_Received_by_Household_Income_Quintile[
        ["lowest_quintile", "second_quintile", "third_quintile"]
    ].sum(axis=1)
    return Share_Agg_Income_Received_by_Household_Income_Quintile[["year", "lowest_quintile", "middle_class", "highest_quintile", "top 5_percent"]]

def import_household_income_distribution():
    Household_Income_Distribution = pd.read_csv("h17.csv", header=0)
    Household_Income_Distribution.columns = Household_Income_Distribution.columns.str.replace(' ', '_', regex=False)
    Household_Income_Distribution.columns = Household_Income_Distribution.columns.str.replace('$', '', regex=False)
    Household_Income_Distribution.columns = (
        Household_Income_Distribution.columns.str.lower()
    )
    Household_Income_Distribution.rename(
        columns={Household_Income_Distribution.columns[0]: "year"},
        inplace=True
    )

    Household_Income_Distribution['year'] = (
        Household_Income_Distribution['year']
        .astype(str)
        .str.replace(r'\s*\(.*?\)', '', regex=True)
        .str.strip()
        .astype(int)
    )

    # h17.csv has duplicate rows for 2017 (40) vs 2017 and 2013 (39) vs 2013 (38)
    # due to Census methodology updates. Since rows are ordered newest-first,
    # keep="first" retains the newer revised estimates (matching later years).
    Household_Income_Distribution = Household_Income_Distribution.drop_duplicates(
        subset="year", keep="first"
    )

    Household_Income_Distribution["middle_class"] = Household_Income_Distribution[
        ["25,000_to_34,999", "35,000_to_49,999", "50,000_to_74,999"]
    ].sum(axis=1)
    Household_Income_Distribution["lower_class"] = Household_Income_Distribution[
        ["under_15,000", "15,000_to_24,999"]
    ].sum(axis=1)
    Household_Income_Distribution["upper_middle_class"] = Household_Income_Distribution[
        ["75,000_to_99,999"]
    ].sum(axis=1)
    Household_Income_Distribution["upper_class"] = Household_Income_Distribution[
        ["100,000_to_149,999", "150,000_to_199,999", "200,000_and_over"]
    ].sum(axis=1)

    return Household_Income_Distribution[["year", "lower_class", "middle_class", "upper_middle_class", "upper_class"]]
   
def shrinking_lower_class(household_income_distribution):
    hid = household_income_distribution.sort_values("year", ascending=True).reset_index(drop=True)
    for col in ["lower_class", "middle_class", "upper_middle_class", "upper_class"]:
        hid[f"diff_{col}"] = hid[col].diff()
    return hid

def import_MSPUS():
    """Median Sales Price of New Houses Sold in the United States"""
    MSPUS = pd.read_csv("MSPUS.csv", header=0)

    # FRED CSVs typically use 'observation_date' (older downloads use 'DATE')
    MSPUS['observation_date'] = pd.to_datetime(MSPUS['observation_date'])

    # Extract integer year and average the quarters
    annual_mspus = (
        MSPUS.groupby(MSPUS['observation_date'].dt.year, as_index=False)['MSPUS']
        .mean()
        .rename(columns={'observation_date': 'year'})
    )
    return annual_mspus

def diff_housing_prices(MSPUS):
    MSPUS = MSPUS.sort_values("year", ascending=True).reset_index(drop=True)
    MSPUS["diff_housing_prices"] = MSPUS["MSPUS"].diff()
    return MSPUS

def import_m30us():
    m30us = pd.read_csv("MORTGAGE30US.csv", header=0)
    m30us['observation_date'] = pd.to_datetime(m30us['observation_date'])

    annual_m30us = (
                m30us.groupby(m30us['observation_date'].dt.year, as_index=False)['MORTGAGE30US']
                .mean()
                .rename(columns={'observation_date': 'year'})
                .sort_values("year", ascending=True)
                .reset_index(drop=True)
        )
    annual_m30us["diff_m30us"] = annual_m30us["MORTGAGE30US"].diff()
    return annual_m30us


def import_cpi():
    cpi = pd.read_csv('CPIAUCSL.csv', header=0)
    cpi['observation_date'] = pd.to_datetime(cpi['observation_date'])

    annual_cpi = (
            cpi.groupby(cpi['observation_date'].dt.year, as_index=False)['CPIAUCSL']
            .mean()
            .rename(columns={'observation_date': 'year'})
            .sort_values("year", ascending=True)
            .reset_index(drop=True)
        )

    annual_cpi['percent_change_cpi'] = annual_cpi['CPIAUCSL'].pct_change() * 100 

    return annual_cpi

def import_m2():
    m2 = pd.read_csv('M2SL.csv', header=0)
    m2['observation_date'] = pd.to_datetime(m2['observation_date'])

    annual_m2 = (
            m2.groupby(m2['observation_date'].dt.year, as_index=False)['M2SL']
            .mean()
            .rename(columns={'observation_date': 'year'})
            .sort_values("year", ascending=True)
            .reset_index(drop=True)
    )
    annual_m2['percent_change_m2'] = annual_m2['M2SL'].pct_change() * 100 

    return annual_m2

def import_HOUST1F():
    HOUST1F = pd.read_csv('HOUST1F.csv', header=0)
    HOUST1F['observation_date'] = pd.to_datetime(HOUST1F['observation_date'])

    annual_HOUST1F = ( 
                HOUST1F.groupby(HOUST1F['observation_date'].dt.year, as_index=False)['HOUST1F']
                .mean()
                .rename(columns = {'observation_date': 'year'})
                .sort_values('year', ascending=True)
                .reset_index(drop=True)
        )
    annual_HOUST1F['percent_change_HOUST1F'] = annual_HOUST1F['HOUST1F'].pct_change() * 100 

    return annual_HOUST1F

def import_UNRATE():
    """Unemployment Rate (monthly, averaged annually)."""
    unrate = pd.read_csv('UNRATE.csv', header=0)
    unrate['observation_date'] = pd.to_datetime(unrate['observation_date'])

    annual_unrate = (
        unrate.groupby(unrate['observation_date'].dt.year, as_index=False)['UNRATE']
        .mean()
        .rename(columns={'observation_date': 'year'})
        .sort_values('year', ascending=True)
        .reset_index(drop=True)
    )
    annual_unrate['diff_UNRATE'] = annual_unrate['UNRATE'].diff()
    return annual_unrate

def import_HSN1F():
    """New One-Family Houses Sold (monthly SAAR, thousands of units, averaged annually)."""
    hsn1f = pd.read_csv('HSN1F.csv', header=0)
    hsn1f['observation_date'] = pd.to_datetime(hsn1f['observation_date'])

    annual_hsn1f = (
        hsn1f.groupby(hsn1f['observation_date'].dt.year, as_index=False)['HSN1F']
        .mean()
        .rename(columns={'observation_date': 'year'})
        .sort_values('year', ascending=True)
        .reset_index(drop=True)
    )
    annual_hsn1f['percent_change_HSN1F'] = annual_hsn1f['HSN1F'].pct_change() * 100
    return annual_hsn1f

def multiple_regression(housing_prices, hid, m30us):

    # Merge DataFrames on year
    merged = (
        hid.merge(housing_prices, on="year", how="inner")
           .merge(m30us, on="year", how="inner")
    )

    # Leave diff_lower_class out as the baseline to avoid near-perfect multicollinearity
    # (all 4 income-tier shares sum to ~100%, so their diffs sum to ~0).
    feature_cols = [
        "diff_middle_class",
        "diff_upper_middle_class",
        "diff_upper_class",
        "diff_m30us",
    ]
    reg_df = merged[feature_cols + ["diff_housing_prices"]].dropna()

    # Define X (independent) and y (dependent)
    X = sm.add_constant(reg_df[feature_cols])   # adds the intercept term
    y = reg_df["diff_housing_prices"]

    # Fit and view results
    model = sm.OLS(y, X).fit()
    print(model.summary())

def regression_with_upgrade_dummy(housing_prices, hid, m30us):
    """Regress diff_housing_prices on an upward-shift dummy (lower shrinks & middle grows) and diff_m30us."""
    merged = (
        hid.merge(housing_prices, on="year", how="inner")
           .merge(m30us, on="year", how="inner")
    )

    # Drop NaN rows first so the initial .diff() row isn't coded as 0
    reg_df = merged[
        ["diff_lower_class", "diff_middle_class", "diff_m30us", "diff_housing_prices"]
    ].dropna().copy()

    reg_df["upgrade_year"] = (
        (reg_df["diff_lower_class"] < 0) & (reg_df["diff_middle_class"] > 0)
    ).astype(int)

    feature_cols = ["upgrade_year", "diff_m30us"]
    X = sm.add_constant(reg_df[feature_cols])
    y = reg_df["diff_housing_prices"]

    model = sm.OLS(y, X).fit()
    print(f"\n=== REGRESSION WITH UPGRADE_YEAR DUMMY ({reg_df['upgrade_year'].sum()} / {len(reg_df)} years) ===")
    print(model.summary())

def regression_with_interaction(housing_prices, hid, m30us):
    """Regress diff_housing_prices on diff_lower_class, diff_middle_class, their product, and diff_m30us."""
    merged = (
        hid.merge(housing_prices, on="year", how="inner")
           .merge(m30us, on="year", how="inner")
    )

    reg_df = merged[
        ["diff_lower_class", "diff_middle_class", "diff_m30us", "diff_housing_prices"]
    ].dropna().copy()

    reg_df["lower_x_middle"] = reg_df["diff_lower_class"] * reg_df["diff_middle_class"]

    feature_cols = [
        "diff_lower_class",
        "diff_middle_class",
        "lower_x_middle",
        "diff_m30us",
    ]
    X = sm.add_constant(reg_df[feature_cols])
    y = reg_df["diff_housing_prices"]

    model = sm.OLS(y, X).fit()
    print("\n=== REGRESSION WITH LOWER x MIDDLE INTERACTION ===")
    print(model.summary())


def alternate_interaction_regression(housing_prices, hid, m30us, HOUST1F):
    """Interaction model with contemporaneous diff_m30us and percent_change_HOUST1F (n = 54).

    Findings: Adding HOUST1F raised Adj. R-squared from 0.090 to 0.212 while keeping
    lower_x_middle negative and significant (-$10,150, p = 0.044). Contemporaneous
    diff_m30us (+$4,695, p = 0.006) and percent_change_HOUST1F (+$326, p = 0.005)
    are both positive, reflecting same-year boom/inflation dynamics.
    """
    merged = (
            hid.merge(housing_prices, on="year", how="inner")
           .merge(m30us, on="year", how="inner")
           .merge(HOUST1F, on='year', how='inner')
                )
        
    reg_df = merged[
                        ["diff_lower_class", "diff_middle_class", "diff_m30us", "diff_housing_prices", 'percent_change_HOUST1F']
                        ].dropna().copy()

    reg_df["lower_x_middle"] = reg_df["diff_lower_class"] * reg_df["diff_middle_class"]

    feature_cols = [
        "diff_lower_class",
        "diff_middle_class",
        "lower_x_middle",
        "diff_m30us",
        'percent_change_HOUST1F',
    ]
    X = sm.add_constant(reg_df[feature_cols])
    y = reg_df["diff_housing_prices"]

    model = sm.OLS(y, X).fit()
    print("\n=== REGRESSION WITH LOWER x MIDDLE INTERACTION + HOUST1F ===")
    print(model.summary())


def alternate_interaction_regression_lags(housing_prices, hid, m30us, HOUST1F):
    """Test 1-year lags for HOUST1F, M30US, and both (n = 53).

    Findings: Lagging both variables keeps lower_x_middle significant (-$12,870,
    p = 0.029) and flips diff_m30us from +$4,695 (p = 0.006) to -$608 (p = 0.724),
    consistent with same-year mortgage rates reacting to inflation and overheating
    booms rather than causing higher home prices.
    """
    merged = (
        hid.merge(housing_prices, on="year", how="inner")
           .merge(m30us, on="year", how="inner")
           .merge(HOUST1F, on="year", how="inner")
           .sort_values("year", ascending=True)
           .reset_index(drop=True)
    )

    # Create 1-year lags on sorted annual data before dropping NaNs
    merged["percent_change_HOUST1F_lag1"] = merged["percent_change_HOUST1F"].shift(1)
    merged["diff_m30us_lag1"] = merged["diff_m30us"].shift(1)
    merged["lower_x_middle"] = merged["diff_lower_class"] * merged["diff_middle_class"]

    needed_cols = [
        "diff_housing_prices",
        "diff_lower_class",
        "diff_middle_class",
        "lower_x_middle",
        "diff_m30us",
        "diff_m30us_lag1",
        "percent_change_HOUST1F",
        "percent_change_HOUST1F_lag1",
    ]
    # Drop NaNs once so all three models are compared on the exact same years
    reg_df = merged[needed_cols].dropna().copy()
    y = reg_df["diff_housing_prices"]

    specs = [
        (
            "LAG IN HOUST1F ONLY",
            ["diff_lower_class", "diff_middle_class", "lower_x_middle", "diff_m30us", "percent_change_HOUST1F_lag1"],
        ),
        (
            "LAG IN M30US ONLY",
            ["diff_lower_class", "diff_middle_class", "lower_x_middle", "diff_m30us_lag1", "percent_change_HOUST1F"],
        ),
        (
            "LAG IN BOTH HOUST1F AND M30US",
            ["diff_lower_class", "diff_middle_class", "lower_x_middle", "diff_m30us_lag1", "percent_change_HOUST1F_lag1"],
        ),
    ]

    for label, feature_cols in specs:
        X = sm.add_constant(reg_df[feature_cols])
        model = sm.OLS(y, X).fit()
        print(f"\n=== REGRESSION: {label} ===")
        print(model.summary())

def shift_pattern_summary(hid):
    """Count how many years fall into each 4-tier income shift pattern (L, M, UM, U)."""
    diff_cols = [
        "diff_lower_class",
        "diff_middle_class",
        "diff_upper_middle_class",
        "diff_upper_class",
    ]
    df = hid[["year"] + diff_cols].dropna().copy()

    def sign_label(val):
        if val > 0:
            return "+"
        elif val < 0:
            return "-"
        return "0"

    df["pattern"] = (
        "L:" + df["diff_lower_class"].apply(sign_label)
        + " M:" + df["diff_middle_class"].apply(sign_label)
        + " UM:" + df["diff_upper_middle_class"].apply(sign_label)
        + " U:" + df["diff_upper_class"].apply(sign_label)
    )

    summary = (
        df.groupby("pattern", as_index=False)
        .agg(
            year_count=("year", "count"),
            years=("year", lambda s: sorted(s.tolist())),
        )
        .sort_values(["year_count", "pattern"], ascending=[False, True])
        .reset_index(drop=True)
    )

    print(f"\n=== INCOME TIER SHIFT PATTERNS ({len(df)} years total) ===")
    print(summary.to_string(index=False))
    return summary

def plot_housing_and_shift_regimes(
    hsn1f,
    houst1f,
    mspus,
    hid,
    mehoinusa672n,
    mehoinusa646n,
    loan_size,
    save_path="housing_shift_regimes.png",
):
    """Plot HSN1F, HOUST1F, MSPUS, MEHOINUSA672N, MEHOINUSA646N, and loan size."""
    merged = (
        hsn1f[["year", "HSN1F"]]
        .merge(houst1f[["year", "HOUST1F"]], on="year", how="inner")
        .merge(mspus[["year", "MSPUS"]], on="year", how="inner")
        .merge(mehoinusa672n[["year", "MEHOINUSA672N"]], on="year", how="left")
        .merge(mehoinusa646n[["year", "MEHOINUSA646N"]], on="year", how="left")
        .merge(loan_size[["year", "RCMFLOORIGLOANSIZEPCT50"]], on="year", how="left")
        .sort_values("year", ascending=True)
        .reset_index(drop=True)
    )

    # Pull regime years dynamically from shift pattern rules
    diffs = hid.dropna(
        subset=["diff_lower_class", "diff_middle_class", "diff_upper_middle_class", "diff_upper_class"]
    ).copy()

    regimes = [
        {
            "label": "Recession signal (L:+ M:+ UM:- U:-)",
            "years": diffs.loc[
                (diffs["diff_lower_class"] > 0)
                & (diffs["diff_middle_class"] > 0)
                & (diffs["diff_upper_middle_class"] < 0)
                & (diffs["diff_upper_class"] < 0),
                "year",
            ].tolist(),
            "color": "#d62728",
            "text_color": "#991b1b",
            "alpha": 0.14,
            "y": 0.99,
            "va": "top",
        },
        {
            "label": "Broad upward (L:- M:- UM:+ U:+)",
            "years": diffs.loc[
                (diffs["diff_lower_class"] < 0)
                & (diffs["diff_middle_class"] < 0)
                & (diffs["diff_upper_middle_class"] > 0)
                & (diffs["diff_upper_class"] > 0),
                "year",
            ].tolist(),
            "color": "#2563eb",
            "text_color": "#1e40af",
            "alpha": 0.09,
            "y": 0.90,
            "va": "top",
        },
        {
            "label": "Top-tier shift (L:- M:- UM:- U:+)",
            "years": diffs.loc[
                (diffs["diff_lower_class"] < 0)
                & (diffs["diff_middle_class"] < 0)
                & (diffs["diff_upper_middle_class"] < 0)
                & (diffs["diff_upper_class"] > 0),
                "year",
            ].tolist(),
            "color": "#7c3aed",
            "text_color": "#5b21b6",
            "alpha": 0.09,
            "y": 0.10,
            "va": "bottom",
        },
        {
            "label": "Recovery signal (L:- M:+)",
            "years": diffs.loc[
                (diffs["diff_lower_class"] < 0) & (diffs["diff_middle_class"] > 0),
                "year",
            ].tolist(),
            "color": "#2ca02c",
            "text_color": "#166534",
            "alpha": 0.14,
            "y": 0.01,
            "va": "bottom",
        },
    ]

    fig, ax1 = plt.subplots(figsize=(16, 8))
    ax2 = ax1.twinx()

    min_year, max_year = merged["year"].min(), merged["year"].max()

    # Shade and label each regime in its own vertical lane so years don't overlap
    for regime in regimes:
        for yr in regime["years"]:
            if min_year <= yr <= max_year:
                ax1.axvspan(yr - 0.4, yr + 0.4, color=regime["color"], alpha=regime["alpha"], zorder=0)
                ax1.axvline(yr, color=regime["color"], linestyle="--", linewidth=0.6, alpha=0.45, zorder=1)
                ax1.text(
                    yr,
                    regime["y"],
                    str(yr),
                    transform=ax1.get_xaxis_transform(),
                    rotation=90,
                    va=regime["va"],
                    ha="center",
                    fontsize=7.5,
                    color=regime["text_color"],
                    fontweight="bold",
                )

    # Left axis: HSN1F & HOUST1F (thousands of units, SAAR)
    l1, = ax1.plot(merged["year"], merged["HSN1F"], color="#1f77b4", linewidth=2, label="HSN1F (New Home Sales, k)")
    l2, = ax1.plot(merged["year"], merged["HOUST1F"], color="#ff7f0e", linewidth=2, label="HOUST1F (Single-Family Starts, k)")
    ax1.set_xlabel("Year")
    ax1.set_ylabel("Thousands of Units (SAAR)")
    ax1.grid(True, axis="y", linestyle=":", alpha=0.5)

    # Right axis: MSPUS, MEHOINUSA672N, MEHOINUSA646N, & RCMFLOORIGLOANSIZEPCT50 (USD)
    l3, = ax2.plot(merged["year"], merged["MSPUS"], color="#4b5563", linewidth=2.2, label="MSPUS (Median New Home Price)")
    l4, = ax2.plot(
        merged["year"],
        merged["MEHOINUSA672N"],
        color="#0d9488",
        linewidth=2.2,
        linestyle="-",
        label="MEHOINUSA672N (Real Median HH Income, 2025 $)",
    )
    l5, = ax2.plot(
        merged["year"],
        merged["MEHOINUSA646N"],
        color="#be185d",
        linewidth=2.2,
        linestyle="--",
        label="MEHOINUSA646N (Nominal Median HH Income, Current $)",
    )
    l6, = ax2.plot(
        merged["year"],
        merged["RCMFLOORIGLOANSIZEPCT50"],
        color="#92400e",
        linewidth=2.3,
        linestyle="-.",
        label="RCMFLOORIGLOANSIZEPCT50 (Median Orig. Mortgage, Large Banks)",
    )
    ax2.set_ylabel("Dollars (USD)")
    ax2.yaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}"))

    # Place combined legend below the plot so no lines or year labels are covered
    handles = [
        l1,
        l2,
        l3,
        l4,
        l5,
        l6,
        *[
            Patch(facecolor=r["color"], alpha=0.25, edgecolor=r["color"], label=r["label"])
            for r in regimes
        ],
    ]
    ax1.legend(
        handles=handles,
        loc="upper center",
        bbox_to_anchor=(0.5, -0.10),
        ncol=3,
        fontsize=9,
        framealpha=0.95,
    )

    plt.title(
        "New Home Sales (HSN1F), Single-Family Starts (HOUST1F), Prices (MSPUS),\n"
        "Median Household Income (Real & Nominal), and Median Originated Mortgage",
        fontsize=13,
        pad=12,
    )
    fig.tight_layout(rect=[0, 0.08, 1, 1])
    plt.savefig(save_path, dpi=150)
    print(f"\nSaved plot to {save_path}")
    plt.show()

def prepare_cpi_regression_dataset(housing_prices, hid, m30us, houst1f, cpi):
    """Merge and engineer all features needed to run CPI-adjusted OLS regressions.

    Follows the Single Responsibility Principle (SRP): handles only merging,
    chronological sorting, feature engineering (lags, interaction, dummy), and
    missing-value removal so all model specifications are compared on the exact
    same sample of years.

    Parameters
    ----------
    housing_prices : pd.DataFrame
        Annual MSPUS DataFrame containing ``year`` and ``diff_housing_prices``.
    hid : pd.DataFrame
        Annual Census Table H-17 DataFrame containing ``year`` and ``diff_*``
        income-tier columns.
    m30us : pd.DataFrame
        Annual 30-year mortgage rate DataFrame containing ``year`` and ``diff_m30us``.
    houst1f : pd.DataFrame
        Annual single-family housing starts DataFrame containing ``year`` and
        ``percent_change_HOUST1F``.
    cpi : pd.DataFrame
        Annual CPI DataFrame containing ``year`` and ``percent_change_cpi``.

    Returns
    -------
    pd.DataFrame
        Cleaned, chronologically sorted modeling DataFrame with no NaN values in
        any required column, ready for OLS fitting.
    """
    merged = (
        hid.merge(housing_prices, on="year", how="inner")
           .merge(m30us, on="year", how="inner")
           .merge(houst1f, on="year", how="inner")
           .merge(cpi[["year", "percent_change_cpi"]], on="year", how="inner")
           .sort_values("year", ascending=True)
           .reset_index(drop=True)
    )

    # Create 1-year lags on sorted annual data BEFORE dropping NaNs so shifts
    # never jump across missing years.
    merged["percent_change_HOUST1F_lag1"] = merged["percent_change_HOUST1F"].shift(1)
    merged["diff_m30us_lag1"] = merged["diff_m30us"].shift(1)

    # Continuous interaction between lower- and middle-class changes.
    merged["lower_x_middle"] = merged["diff_lower_class"] * merged["diff_middle_class"]

    needed_cols = [
        "year",
        "diff_housing_prices",
        "diff_lower_class",
        "diff_middle_class",
        "diff_upper_middle_class",
        "diff_upper_class",
        "lower_x_middle",
        "diff_m30us",
        "diff_m30us_lag1",
        "percent_change_HOUST1F",
        "percent_change_HOUST1F_lag1",
        "percent_change_cpi",
    ]

    # Drop NaNs once across all required columns for an apples-to-apples sample.
    reg_df = merged[needed_cols].dropna().copy()

    # Construct binary dummy AFTER dropping NaNs so initial .diff() rows are
    # never silently coded as 0.
    reg_df["upgrade_year"] = (
        (reg_df["diff_lower_class"] < 0) & (reg_df["diff_middle_class"] > 0)
    ).astype(int)

    return reg_df

def run_regressions_with_cpi(housing_prices, hid, m30us, houst1f, cpi):
    """Fit and print all prior OLS specifications with CPI inflation added.

    Follows the Single Responsibility Principle (SRP): delegates all merging and
    feature engineering to ``prepare_cpi_regression_dataset`` and is responsible
    only for specifying, fitting, reporting, and returning the OLS models.

    Parameters
    ----------
    housing_prices, hid, m30us, houst1f, cpi : pd.DataFrame
        Annual DataFrames passed directly to ``prepare_cpi_regression_dataset``.

    Returns
    -------
    dict[str, statsmodels.regression.linear_model.RegressionResultsWrapper]
        Mapping of specification name to its fitted statsmodels OLS result.
    """
    reg_df = prepare_cpi_regression_dataset(housing_prices, hid, m30us, houst1f, cpi)
    y = reg_df["diff_housing_prices"]

    # Every applicable regression specification run earlier, now controlling for
    # annual CPI inflation (percent_change_cpi).
    specs = [
        (
            "MULTIPLE REGRESSION (BASELINE: LOWER CLASS) + CPI",
            ["diff_middle_class", "diff_upper_middle_class", "diff_upper_class", "diff_m30us", "percent_change_cpi"],
        ),
        (
            "UPGRADE_YEAR DUMMY + CPI",
            ["upgrade_year", "diff_m30us", "percent_change_cpi"],
        ),
        (
            "LOWER x MIDDLE INTERACTION + CPI",
            ["diff_lower_class", "diff_middle_class", "lower_x_middle", "diff_m30us", "percent_change_cpi"],
        ),
        (
            "LOWER x MIDDLE INTERACTION + HOUST1F + CPI",
            ["diff_lower_class", "diff_middle_class", "lower_x_middle", "diff_m30us", "percent_change_HOUST1F", "percent_change_cpi"],
        ),
        (
            "LAG IN HOUST1F ONLY + CPI",
            ["diff_lower_class", "diff_middle_class", "lower_x_middle", "diff_m30us", "percent_change_HOUST1F_lag1", "percent_change_cpi"],
        ),
        (
            "LAG IN M30US ONLY + CPI",
            ["diff_lower_class", "diff_middle_class", "lower_x_middle", "diff_m30us_lag1", "percent_change_HOUST1F", "percent_change_cpi"],
        ),
        (
            "LAG IN BOTH HOUST1F AND M30US + CPI",
            ["diff_lower_class", "diff_middle_class", "lower_x_middle", "diff_m30us_lag1", "percent_change_HOUST1F_lag1", "percent_change_cpi"],
        ),
    ]

    results = {}
    for label, feature_cols in specs:
        X = sm.add_constant(reg_df[feature_cols])
        model = sm.OLS(y, X).fit()
        results[label] = model
        print(f"\n=== {label} (n = {len(reg_df)}) ===")
        print(model.summary())

    return results

def import_WPUSI012011():
    """Import and annualize FRED Construction Materials PPI (WPUSI012011).

    Follows the Single Responsibility Principle (SRP): loads the raw monthly
    index, aggregates to annual averages (never sums, since PPI is an index),
    and calculates annual percent change.

    Returns
    -------
    pd.DataFrame
        Annual DataFrame with columns ``year``, ``WPUSI012011``, and
        ``percent_change_WPUSI012011``, sorted ascending by ``year``.
    """
    wpusi = pd.read_csv("WPUSI012011.csv", header=0)
    wpusi["observation_date"] = pd.to_datetime(wpusi["observation_date"])

    annual_wpusi = (
        wpusi.groupby(wpusi["observation_date"].dt.year, as_index=False)["WPUSI012011"]
        .mean()
        .rename(columns={"observation_date": "year"})
        .sort_values("year", ascending=True)
        .reset_index(drop=True)
    )
    annual_wpusi["percent_change_WPUSI012011"] = annual_wpusi["WPUSI012011"].pct_change() * 100
    return annual_wpusi


def import_MEHOINUSA672N():
    """Import FRED Real Median Household Income (MEHOINUSA672N).

    Follows the Single Responsibility Principle (SRP): loads the annual CSV
    (1984-2025, 2025 C-CPI-U dollars), extracts the integer year, and computes
    year-over-year level and percent changes.

    Returns
    -------
    pd.DataFrame
        Annual DataFrame with columns ``year``, ``MEHOINUSA672N``,
        ``diff_MEHOINUSA672N``, and ``percent_change_MEHOINUSA672N``,
        sorted ascending by ``year``.
    """
    income = pd.read_csv("MEHOINUSA672N.csv", header=0)
    income["observation_date"] = pd.to_datetime(income["observation_date"])
    income["year"] = income["observation_date"].dt.year

    annual_income = (
        income[["year", "MEHOINUSA672N"]]
        .sort_values("year", ascending=True)
        .reset_index(drop=True)
    )
    annual_income["diff_MEHOINUSA672N"] = annual_income["MEHOINUSA672N"].diff()
    annual_income["percent_change_MEHOINUSA672N"] = (
        annual_income["MEHOINUSA672N"].pct_change() * 100
    )
    return annual_income


def import_MEHOINUSA646N():
    """Import FRED Nominal Median Household Income (MEHOINUSA646N).

    Follows the Single Responsibility Principle (SRP): loads the annual CSV
    (1984-2025, current dollars), extracts the integer year, and computes
    year-over-year level and percent changes.

    Returns
    -------
    pd.DataFrame
        Annual DataFrame with columns ``year``, ``MEHOINUSA646N``,
        ``diff_MEHOINUSA646N``, and ``percent_change_MEHOINUSA646N``,
        sorted ascending by ``year``.
    """
    income = pd.read_csv("MEHOINUSA646N.csv", header=0)
    income["observation_date"] = pd.to_datetime(income["observation_date"])
    income["year"] = income["observation_date"].dt.year

    annual_income = (
        income[["year", "MEHOINUSA646N"]]
        .sort_values("year", ascending=True)
        .reset_index(drop=True)
    )
    annual_income["diff_MEHOINUSA646N"] = annual_income["MEHOINUSA646N"].diff()
    annual_income["percent_change_MEHOINUSA646N"] = (
        annual_income["MEHOINUSA646N"].pct_change() * 100
    )
    return annual_income


def import_RCMFLOORIGLOANSIZEPCT50():
    """Import and annualize FRED median mortgage origination size (RCMFLOORIGLOANSIZEPCT50).

    Follows the Single Responsibility Principle (SRP): loads the quarterly
    large-bank FR Y-14M series (Q3 2012-Q2 2026, U.S. dollars), averages the
    quarters by calendar year, and computes year-over-year level and percent changes.

    Returns
    -------
    pd.DataFrame
        Annual DataFrame with columns ``year``, ``RCMFLOORIGLOANSIZEPCT50``,
        ``diff_RCMFLOORIGLOANSIZEPCT50``, and
        ``percent_change_RCMFLOORIGLOANSIZEPCT50``, sorted ascending by ``year``.
    """
    loans = pd.read_csv("RCMFLOORIGLOANSIZEPCT50.csv", header=0)
    loans["observation_date"] = pd.to_datetime(loans["observation_date"])

    annual_loans = (
        loans.groupby(loans["observation_date"].dt.year, as_index=False)[
            "RCMFLOORIGLOANSIZEPCT50"
        ]
        .mean()
        .rename(columns={"observation_date": "year"})
        .sort_values("year", ascending=True)
        .reset_index(drop=True)
    )
    annual_loans["diff_RCMFLOORIGLOANSIZEPCT50"] = (
        annual_loans["RCMFLOORIGLOANSIZEPCT50"].diff()
    )
    annual_loans["percent_change_RCMFLOORIGLOANSIZEPCT50"] = (
        annual_loans["RCMFLOORIGLOANSIZEPCT50"].pct_change() * 100
    )
    return annual_loans

def prepare_wpusi_regression_dataset(housing_prices, hid, houst1f, wpusi):
    """Merge and engineer features for the construction-materials OLS model.

    Follows the Single Responsibility Principle (SRP): handles only merging,
    chronological sorting, creating the 1-year HOUST1F lag and lower x middle
    interaction, and dropping missing rows.

    Parameters
    ----------
    housing_prices : pd.DataFrame
        Annual MSPUS DataFrame with ``year`` and ``diff_housing_prices``.
    hid : pd.DataFrame
        Annual Census Table H-17 DataFrame with ``year``, ``diff_lower_class``,
        and ``diff_middle_class``.
    houst1f : pd.DataFrame
        Annual single-family housing starts DataFrame with ``year`` and
        ``percent_change_HOUST1F``.
    wpusi : pd.DataFrame
        Annual WPUSI012011 DataFrame with ``year`` and
        ``percent_change_WPUSI012011``.

    Returns
    -------
    pd.DataFrame
        Cleaned, chronologically sorted modeling DataFrame with no NaN values.
    """
    merged = (
        hid.merge(housing_prices, on="year", how="inner")
           .merge(houst1f, on="year", how="inner")
           .merge(wpusi[["year", "percent_change_WPUSI012011"]], on="year", how="inner")
           .sort_values("year", ascending=True)
           .reset_index(drop=True)
    )

    # Create 1-year lag BEFORE dropping NaNs so shifts never cross gaps.
    merged["percent_change_HOUST1F_lag1"] = merged["percent_change_HOUST1F"].shift(1)
    merged["lower_x_middle"] = merged["diff_lower_class"] * merged["diff_middle_class"]

    needed_cols = [
        "year",
        "diff_housing_prices",
        "diff_lower_class",
        "diff_middle_class",
        "lower_x_middle",
        "percent_change_HOUST1F_lag1",
        "percent_change_WPUSI012011",
    ]
    return merged[needed_cols].dropna().copy()

def regression_with_wpusi(housing_prices, hid, houst1f, wpusi):
    """Regress diff_housing_prices on income shifts, lagged HOUST1F, and WPUSI012011.

    Follows the Single Responsibility Principle (SRP): delegates all data
    preparation to ``prepare_wpusi_regression_dataset`` and only fits, prints,
    and returns the OLS model.

    Parameters
    ----------
    housing_prices, hid, houst1f, wpusi : pd.DataFrame
        Annual DataFrames passed to ``prepare_wpusi_regression_dataset``.

    Returns
    -------
    statsmodels.regression.linear_model.RegressionResultsWrapper
        Fitted statsmodels OLS result object.
    """
    reg_df = prepare_wpusi_regression_dataset(housing_prices, hid, houst1f, wpusi)

    feature_cols = [
        "diff_lower_class",
        "diff_middle_class",
        "lower_x_middle",
        "percent_change_HOUST1F_lag1",
        "percent_change_WPUSI012011",
    ]
    X = sm.add_constant(reg_df[feature_cols])
    y = reg_df["diff_housing_prices"]

    model = sm.OLS(y, X).fit()
    print(f"\n=== REGRESSION: INCOME SHIFTS + HOUST1F_LAG1 + WPUSI012011 (n = {len(reg_df)}) ===")
    print(model.summary())
    return model

def prepare_wpusi_only_dataset(housing_prices, hid, wpusi):
    """Merge and engineer features for the income-shifts + WPUSI012011 model (no HOUST1F).

    Follows the Single Responsibility Principle (SRP): handles only merging,
    chronological sorting, creating ``lower_x_middle``, and dropping NaNs.

    Parameters
    ----------
    housing_prices : pd.DataFrame
        Annual MSPUS DataFrame with ``year`` and ``diff_housing_prices``.
    hid : pd.DataFrame
        Annual Census Table H-17 DataFrame with ``year``, ``diff_lower_class``,
        and ``diff_middle_class``.
    wpusi : pd.DataFrame
        Annual WPUSI012011 DataFrame with ``year`` and
        ``percent_change_WPUSI012011``.

    Returns
    -------
    pd.DataFrame
        Cleaned, chronologically sorted modeling DataFrame with no NaN values.
    """
    merged = (
        hid.merge(housing_prices, on="year", how="inner")
           .merge(wpusi[["year", "percent_change_WPUSI012011"]], on="year", how="inner")
           .sort_values("year", ascending=True)
           .reset_index(drop=True)
    )
    merged["lower_x_middle"] = merged["diff_lower_class"] * merged["diff_middle_class"]

    needed_cols = [
        "year",
        "diff_housing_prices",
        "diff_lower_class",
        "diff_middle_class",
        "lower_x_middle",
        "percent_change_WPUSI012011",
    ]
    return merged[needed_cols].dropna().copy()

def regression_with_wpusi_only(housing_prices, hid, wpusi):
    """Regress diff_housing_prices on income shifts and WPUSI012011 (without HOUST1F).

    Follows the Single Responsibility Principle (SRP): delegates data
    preparation to ``prepare_wpusi_only_dataset`` and only fits, prints, and
    returns the OLS model.

    Parameters
    ----------
    housing_prices, hid, wpusi : pd.DataFrame
        Annual DataFrames passed to ``prepare_wpusi_only_dataset``.

    Returns
    -------
    statsmodels.regression.linear_model.RegressionResultsWrapper
        Fitted statsmodels OLS result object.
    """
    reg_df = prepare_wpusi_only_dataset(housing_prices, hid, wpusi)

    feature_cols = [
        "diff_lower_class",
        "diff_middle_class",
        "lower_x_middle",
        "percent_change_WPUSI012011",
    ]
    X = sm.add_constant(reg_df[feature_cols])
    y = reg_df["diff_housing_prices"]

    model = sm.OLS(y, X).fit()
    print(f"\n=== REGRESSION: INCOME SHIFTS + WPUSI012011 (NO HOUST1F, n = {len(reg_df)}) ===")
    print(model.summary())
    return model


def prepare_wpusi_loan_dataset(housing_prices, hid, wpusi, loan_size):
    """Merge and engineer features for the income-shifts + WPUSI012011 + loan-size model.

    Follows the Single Responsibility Principle (SRP): handles only merging,
    chronological sorting, creating ``lower_x_middle``, and dropping NaNs.

    Parameters
    ----------
    housing_prices : pd.DataFrame
        Annual MSPUS DataFrame with ``year`` and ``diff_housing_prices``.
    hid : pd.DataFrame
        Annual Census Table H-17 DataFrame with ``year``, ``diff_lower_class``,
        and ``diff_middle_class``.
    wpusi : pd.DataFrame
        Annual WPUSI012011 DataFrame with ``year`` and
        ``percent_change_WPUSI012011``.
    loan_size : pd.DataFrame
        Annual RCMFLOORIGLOANSIZEPCT50 DataFrame with ``year`` and
        ``diff_RCMFLOORIGLOANSIZEPCT50``.

    Returns
    -------
    pd.DataFrame
        Cleaned, chronologically sorted modeling DataFrame with no NaN values.
    """
    merged = (
        hid.merge(housing_prices, on="year", how="inner")
           .merge(wpusi[["year", "percent_change_WPUSI012011"]], on="year", how="inner")
           .merge(loan_size[["year", "diff_RCMFLOORIGLOANSIZEPCT50"]], on="year", how="inner")
           .sort_values("year", ascending=True)
           .reset_index(drop=True)
    )
    merged["lower_x_middle"] = merged["diff_lower_class"] * merged["diff_middle_class"]

    needed_cols = [
        "year",
        "diff_housing_prices",
        "diff_lower_class",
        "diff_middle_class",
        "lower_x_middle",
        "percent_change_WPUSI012011",
        "diff_RCMFLOORIGLOANSIZEPCT50",
    ]
    return merged[needed_cols].dropna().copy()


def regression_with_wpusi_and_loan(housing_prices, hid, wpusi, loan_size):
    """Regress diff_housing_prices on income shifts, WPUSI012011, and median loan size.

    Follows the Single Responsibility Principle (SRP): delegates data
    preparation to ``prepare_wpusi_loan_dataset`` and only fits, prints, and
    returns the OLS model.

    Parameters
    ----------
    housing_prices, hid, wpusi, loan_size : pd.DataFrame
        Annual DataFrames passed to ``prepare_wpusi_loan_dataset``.

    Returns
    -------
    statsmodels.regression.linear_model.RegressionResultsWrapper
        Fitted statsmodels OLS result object.
    """
    reg_df = prepare_wpusi_loan_dataset(housing_prices, hid, wpusi, loan_size)

    feature_cols = [
        "diff_lower_class",
        "diff_middle_class",
        "lower_x_middle",
        "percent_change_WPUSI012011",
        "diff_RCMFLOORIGLOANSIZEPCT50",
    ]
    X = sm.add_constant(reg_df[feature_cols])
    y = reg_df["diff_housing_prices"]

    model = sm.OLS(y, X).fit()
    print(
        "\n=== REGRESSION: INCOME SHIFTS + WPUSI012011 + 50TH PCT LOAN SIZE "
        f"(NO HOUST1F, n = {len(reg_df)}) ==="
    )
    print(model.summary())
    return model


def regression_mspus_onto_loan(mspus, loan_size):
    """Regress annual MSPUS onto median originated loan size (RCMFLOORIGLOANSIZEPCT50).

    Follows the Single Responsibility Principle (SRP): merges annual MSPUS and
    RCMFLOORIGLOANSIZEPCT50 on ``year``, drops missing rows, fits OLS, and
    returns the fitted statsmodels result.

    Parameters
    ----------
    mspus : pd.DataFrame
        Annual MSPUS DataFrame with columns ``year`` and ``MSPUS``.
    loan_size : pd.DataFrame
        Annual RCMFLOORIGLOANSIZEPCT50 DataFrame with columns ``year`` and
        ``RCMFLOORIGLOANSIZEPCT50``.

    Returns
    -------
    statsmodels.regression.linear_model.RegressionResultsWrapper
        Fitted statsmodels OLS result object.
    """
    reg_df = (
        mspus[["year", "MSPUS"]]
        .merge(loan_size[["year", "RCMFLOORIGLOANSIZEPCT50"]], on="year", how="inner")
        .sort_values("year", ascending=True)
        .dropna()
        .reset_index(drop=True)
    )

    X = sm.add_constant(reg_df[["RCMFLOORIGLOANSIZEPCT50"]])
    y = reg_df["MSPUS"]

    model = sm.OLS(y, X).fit()
    print(f"\n=== REGRESSION: MSPUS ~ RCMFLOORIGLOANSIZEPCT50 (n = {len(reg_df)}) ===")
    print(model.summary())
    return model


def regression_loan_onto_houst1f(loan_size, houst1f):
    """Regress annual median originated loan size (RCMFLOORIGLOANSIZEPCT50) onto HOUST1F.

    Follows the Single Responsibility Principle (SRP): merges annual
    RCMFLOORIGLOANSIZEPCT50 and HOUST1F on ``year``, drops missing rows, fits
    OLS, and returns the fitted statsmodels result.

    Parameters
    ----------
    loan_size : pd.DataFrame
        Annual RCMFLOORIGLOANSIZEPCT50 DataFrame with columns ``year`` and
        ``RCMFLOORIGLOANSIZEPCT50``.
    houst1f : pd.DataFrame
        Annual single-family housing starts DataFrame with columns ``year`` and
        ``HOUST1F``.

    Returns
    -------
    statsmodels.regression.linear_model.RegressionResultsWrapper
        Fitted statsmodels OLS result object.
    """
    reg_df = (
        loan_size[["year", "RCMFLOORIGLOANSIZEPCT50"]]
        .merge(houst1f[["year", "HOUST1F"]], on="year", how="inner")
        .sort_values("year", ascending=True)
        .dropna()
        .reset_index(drop=True)
    )

    X = sm.add_constant(reg_df[["HOUST1F"]])
    y = reg_df["RCMFLOORIGLOANSIZEPCT50"]

    model = sm.OLS(y, X).fit()
    print(f"\n=== REGRESSION: HOUST1F ~ RCMFLOORIGLOANSIZEPCT50 (n = {len(reg_df)}) ===")
    print(model.summary())
    return model

def refit_with_newey_west(model, label="MODEL", maxlags=2):
    """Refit an existing statsmodels OLS result using Newey-West (HAC) standard errors.

    Follows the Single Responsibility Principle (SRP): accepts any already-fitted
    OLS model (no data merging or feature engineering) and adjusts its covariance
    matrix for heteroskedasticity and autocorrelation (e.g., low Durbin-Watson).

    Coefficients and R-squared stay identical to standard OLS; only standard
    errors, t/z-statistics, p-values, and confidence intervals change.

    Parameters
    ----------
    model : statsmodels.regression.linear_model.RegressionResultsWrapper
        A fitted statsmodels OLS result object.
    label : str, default "MODEL"
        Label printed in the output header.
    maxlags : int, default 2
        Number of autocorrelation lags for the Newey-West kernel.

    Returns
    -------
    statsmodels.regression.linear_model.RegressionResultsWrapper
        Refitted result object with HAC (Newey-West) covariance.
    """
    hac_model = model.get_robustcov_results(cov_type="HAC", maxlags=maxlags)
    print(f"\n=== {label} (NEWEY-WEST HAC, maxlags={maxlags}) ===")
    print(hac_model.summary())
    return hac_model


def save_regression_summary_png(model, filename, title=None, dpi=200):
    """Render a statsmodels regression summary table to a PNG image.

    Follows the Single Responsibility Principle (SRP): accepts any fitted
    statsmodels result (standard OLS or HAC/Newey-West) and saves its
    text summary as a clean monospace PNG.

    Parameters
    ----------
    model : statsmodels.regression.linear_model.RegressionResultsWrapper
        Fitted statsmodels result object.
    filename : str
        Output PNG path (e.g. ``"reg_mspus_loan_hac.png"``).
    title : str, optional
        Header text displayed above the summary table.
    dpi : int, default 200
        Output image resolution.
    """
    summary_text = model.summary().as_text()
    full_text = f"{title}\n\n{summary_text}" if title else summary_text

    lines = full_text.splitlines()
    n_lines = len(lines)
    max_cols = max(len(line) for line in lines)

    fig_w = max(8.0, max_cols * 0.085)
    fig_h = max(3.5, n_lines * 0.21)

    fig, ax = plt.subplots(figsize=(fig_w, fig_h))
    fig.patch.set_facecolor("white")
    ax.set_axis_off()
    ax.text(
        0.01,
        0.99,
        full_text,
        transform=ax.transAxes,
        fontfamily="monospace",
        fontsize=9.5,
        va="top",
        ha="left",
        color="#111827",
    )

    plt.savefig(filename, dpi=dpi, bbox_inches="tight", pad_inches=0.25, facecolor="white")
    plt.close(fig)
    print(f"Saved regression summary image to {filename}")

if __name__ == "__main__":
    df1 = import_share_agg_income_received_by_household_income_quintile()
    print("SHARE AGG INCOME RECEIVED BY HOUSEHOLD INCOME QUINTILE")
    print(df1.head(20))
    
    df2 = import_household_income_distribution()
    print("HOUSEHOLD INCOME DISTRIBUTION")
    print(df2.head(20))

    hid = shrinking_lower_class(df2)

    print("DIFFERENCE IN LOWER CLASS")
    print(hid.head(40))

    shift_pattern_summary(hid)

    df3 = import_MSPUS()
    
    print("MSPUS")
    print(df3.head(20))

    dhp = diff_housing_prices(df3)
    
    m30us = import_m30us()
    houst1f = import_HOUST1F()
    cpi = import_cpi()
    unrate = import_UNRATE()
    hsn1f = import_HSN1F()
    wpusi = import_WPUSI012011()
    mehoinusa672n = import_MEHOINUSA672N()
    mehoinusa646n = import_MEHOINUSA646N()
    loan_size = import_RCMFLOORIGLOANSIZEPCT50()

    multiple_regression(dhp, hid, m30us)
    regression_with_upgrade_dummy(dhp, hid, m30us)
    regression_with_interaction(dhp, hid, m30us)
    alternate_interaction_regression(dhp, hid, m30us, houst1f)
    alternate_interaction_regression_lags(dhp, hid, m30us, houst1f)
    run_regressions_with_cpi(dhp, hid, m30us, houst1f, cpi)
    regression_with_wpusi(dhp, hid, houst1f, wpusi)
    wpusi_only_model = regression_with_wpusi_only(dhp, hid, wpusi)
    wpusi_only_hac = refit_with_newey_west(
        wpusi_only_model,
        label="INCOME SHIFTS + WPUSI012011 (NO HOUST1F)",
        maxlags=2,
    )
    save_regression_summary_png(
        wpusi_only_hac,
        "reg_wpusi_only_hac.png",
        title="INCOME SHIFTS + WPUSI012011 (NO HOUST1F) — Newey-West HAC (maxlags=2)",
    )
    wpusi_loan_model = regression_with_wpusi_and_loan(dhp, hid, wpusi, loan_size)
    refit_with_newey_west(
        wpusi_loan_model,
        label="INCOME SHIFTS + WPUSI012011 + 50TH PCT LOAN SIZE (NO HOUST1F)",
        maxlags=2,
    )
    mspus_loan_model = regression_mspus_onto_loan(df3, loan_size)
    mspus_loan_hac = refit_with_newey_west(
        mspus_loan_model,
        label="MSPUS ~ RCMFLOORIGLOANSIZEPCT50",
        maxlags=2,
    )
    save_regression_summary_png(
        mspus_loan_hac,
        "reg_mspus_loan_hac.png",
        title="MSPUS ~ RCMFLOORIGLOANSIZEPCT50 — Newey-West HAC (maxlags=2)",
    )
    loan_houst1f_model = regression_loan_onto_houst1f(loan_size, houst1f)
    loan_houst1f_hac = refit_with_newey_west(
        loan_houst1f_model,
        label="RCMFLOORIGLOANSIZEPCT50 ~ HOUST1F",
        maxlags=2,
    )
    save_regression_summary_png(
        loan_houst1f_hac,
        "reg_loan_houst1f_hac.png",
        title="RCMFLOORIGLOANSIZEPCT50 ~ HOUST1F — Newey-West HAC (maxlags=2)",
    )

    plot_housing_and_shift_regimes(
        hsn1f, houst1f, df3, hid, mehoinusa672n, mehoinusa646n, loan_size
    )
    # cost to build a home