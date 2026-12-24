'''
I think banks have a lot of control over housing prices via their willingness to lend money. 
The more money banks are willing to lend a given individual, the more that individual can afford to pay for a house, which can drive up housing prices. 
I think price fixing/manipulation is a possibility, but I don't have any evidence to support that claim.

That being said, constantly rising housing prices can be a problem for many people, especially those who are trying to buy their first home. Moreover, 
it is unsustainable for housing prices to rise indefinitely, and at some point, they will have to stabilize or even decrease, particularly when there is a surplus of land. 

Houses are not a store of wealth for the middle class and have never been a store of wealth.

If middle class homes grow in value as the middle class grows in income and size, then limits on that would produce a limit on middle class home values. Another interesting
thing to look at would be the cost to build a new home versus the price of a new home and mortgage (and approval amounts) over time. 

This data analysis project will explore credit-driven demand, structural affordability limits, and the "real" return on homeownership for the middle class.
I will test for pro-cyclical lending or banks loosening credit during booms, which inflates prices, and tightening during busts. I will also examine how 
housing prices react to a growing middle class and whether there is a ceiling to housing prices when the middle class becomes saturated. 
My thesis is that as the middle class grows, housing prices rise all else equal. When the middle class becomes saturated, housing prices reach a ceiling. 


Periods where the lower class shrinks rapidly (expanding the middle class) should show strong positive home price growth, all else equal.
Periods where the middle class shrinks rapidly (expanding the lower class) should show strong negative home price growth, all else equal.
Periods where the middle class stays constant should show flat home price growth, all else equal.
A period where the middle class stays constant after a period of rapid growth should show flat home price growth, all else equal.

If home prices keep climbing sharply during decades when the middle-class share is flat or shrinking (which has happened in parts of the U.S. since 2000), 
then another factor—like credit expansion, falling interest rates, investor demand, or supply constraints—is driving prices past the middle-class ceiling.

Sources: Mankiw & Weil (1989): The classic paper behind the demographic demand-saturation hypothesis ("The Baby Boom, the Baby Bust, and the Housing Market"), 
Lee, J. (2023) — Demographic Shifts, Macroprudential Policies, and House Prices (International Journal of Central Banking), Berisha, E. (2021) — Income Inequality and House Prices Across U.S. States
'''

import pandas as pd 

Share_of_Aggregate_Income_Received_by_Household_Income_Quintile = pd.read_csv("h02ar.csv")