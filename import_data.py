import pandas as pd 

Share_Agg_Income_Received_by_Household_Income_Quintile = pd.read_csv("h02ar.csv", header=0) #Useful dataset, but I'd like to also see number of people in each quintile

Share_Agg_Income_Received_by_Household_Income_Quintile.columns = Share_Agg_Income_Received_by_Household_Income_Quintile.columns.str.replace('\n', '_', regex=False)

print(Share_Agg_Income_Received_by_Household_Income_Quintile.head())

print(Share_Agg_Income_Received_by_Household_Income_Quintile.columns)


print(list(Share_Agg_Income_Received_by_Household_Income_Quintile.columns)[1])

Share_Agg_Income_Received_by_Household_Income_Quintile.rename(
    columns={Share_Agg_Income_Received_by_Household_Income_Quintile.columns[1]: "number_thousands"},
    inplace=True
)

Share_Agg_Income_Received_by_Household_Income_Quintile.columns = (
    Share_Agg_Income_Received_by_Household_Income_Quintile.columns.str.lower()
)

print(Share_Agg_Income_Received_by_Household_Income_Quintile.head())

Share_Agg_Income_Received_by_Household_Income_Quintile["middle_class"] = Share_Agg_Income_Received_by_Household_Income_Quintile[
    ["lowest_quintile", "second_quintile", "third_quintile"]
].sum(axis=1)

print(Share_Agg_Income_Received_by_Household_Income_Quintile[["year", "lowest_quintile", "middle_class", "highest_quintile", "top 5_percent"]].head())