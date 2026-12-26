import pandas as pd 
import statsmodels.api as sm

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

    multiple_regression(dhp, hid, m30us)
    regression_with_upgrade_dummy(dhp, hid, m30us)
    regression_with_interaction(dhp, hid, m30us)
    alternate_interaction_regression(dhp, hid, m30us, houst1f)
    alternate_interaction_regression_lags(dhp, hid, m30us, houst1f)

    shift_pattern_summary(hid)
    # cost to build a home