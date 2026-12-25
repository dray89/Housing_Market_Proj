import pandas as pd 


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
   


if __name__ == "__main__":
    #df1 = import_share_agg_income_received_by_household_income_quintile()
    df2 = import_household_income_distribution()
    #print(df1.head(20))
    print(df2.head(20))