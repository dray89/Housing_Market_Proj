import pandas as pd 


def import_share_agg_income_received_by_household_income_quintile():
    Share_Agg_Income_Received_by_Household_Income_Quintile = pd.read_csv("h02ar.csv", header=0) 
    Share_Agg_Income_Received_by_Household_Income_Quintile.columns = Share_Agg_Income_Received_by_Household_Income_Quintile.columns.str.replace('\n', '_', regex=False)
   
    Share_Agg_Income_Received_by_Household_Income_Quintile.rename(
        columns={Share_Agg_Income_Received_by_Household_Income_Quintile.columns[1]: "number_thousands"},
        inplace=True
    )
    Share_Agg_Income_Received_by_Household_Income_Quintile.columns = (
        Share_Agg_Income_Received_by_Household_Income_Quintile.columns.str.lower()
    )

    Share_Agg_Income_Received_by_Household_Income_Quintile["middle_class"] = Share_Agg_Income_Received_by_Household_Income_Quintile[
        ["lowest_quintile", "second_quintile", "third_quintile"]
    ].sum(axis=1)
    return Share_Agg_Income_Received_by_Household_Income_Quintile[["year", "lowest_quintile", "middle_class", "highest_quintile", "top 5_percent"]]

