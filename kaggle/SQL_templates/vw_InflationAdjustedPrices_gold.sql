-------------------------------------------------
--- Template for creating InterannualTrend table
-------------------------------------------------

CREATE VIEW vw_InflationAdjustedPrices_gold AS
WITH MaxCPI AS (
    -- Replicates: cpi_2023 = merged_df['CPIAUCSL'].max() in python code
    SELECT MAX(CPIAUCSL) AS cpi_2023
    FROM vw_inflation_adjusted_prices
)
SELECT 
    C.year,
    C.month,
    C.stateDescription,
    C.sectorName,
    C.revenue,
    C.sales,
    -- Replicates: df_choice['avg_nominal_price_per_kwh'] = revenue / sales
    -- Using NULLIF to prevent division by zero errors
    CAST(C.revenue AS FLOAT) / NULLIF(C.sales, 0) AS avg_nominal_price_per_kwh,

    -- Replicates: df_choice['avg_real_price_per_kwh'] = nominal * (cpi_2023 / current_cpi) in python code
    (CAST(C.revenue AS FLOAT) / NULLIF(C.sales, 0)) * 
        (D.cpi_2023 / NULLIF(C.CPIAUCSL, 0)) AS avg_real_price_per_kwh,
    
    C.CPIAUCSL as current_cpi,
    D.cpi_2023 as base_cpi_value
FROM vw_inflation_adjusted_prices_valid_states_and_sectors AS C
CROSS JOIN MaxCPI AS D
WHERE 
    -- Replicates: df_choice.dropna(subset=['avg_nominal_price_per_kwh', 'avg_real_price_per_kwh']) in python code
    C.revenue IS NOT NULL 
    AND C.sales > 0 
    AND C.CPIAUCSL IS NOT NULL;