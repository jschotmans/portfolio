-------------------------------------------------
--- Template for creating InterannualTrend table
-------------------------------------------------

CREATE VIEW vw_InflationAdjustedPrices_gold AS
WITH MaxCPI AS (
    -- Replicates: cpi_2023 = merged_df['CPIAUCSL'].max() in python code
    SELECT MAX(CPIAUCSL) AS cpi_2023
    FROM vw_InflationAdjustedPrices_join_of_source_tables_bronze
)
SELECT 
    s.year,
    s.month,
    s.stateDescription,
    s.sectorName,
    s.revenue,
    s.sales,
    -- Replicates: df_choice['avg_nominal_price_per_kwh'] = revenue / sales
    -- Using NULLIF to prevent division by zero errors
    CAST(s.revenue AS FLOAT) / NULLIF(s.sales, 0) AS avg_nominal_price_per_kwh,

    -- Replicates: df_choice['avg_real_price_per_kwh'] = nominal * (cpi_2023 / current_cpi) in python code
    (CAST(s.revenue AS FLOAT) / NULLIF(s.sales, 0)) * 
        (m.cpi_2023 / NULLIF(s.CPIAUCSL, 0)) AS avg_real_price_per_kwh,
    
    s.CPIAUCSL as current_cpi,
    m.cpi_2023 as base_cpi_value
FROM vw_InflationAdjustedPrices_valid_states_and_sectors_silver AS s
CROSS JOIN MaxCPI AS m
WHERE 
    -- Replicates: df_choice.dropna(subset=['avg_nominal_price_per_kwh', 'avg_real_price_per_kwh']) in python code
    s.revenue IS NOT NULL 
    AND s.sales > 0 
    AND s.CPIAUCSL IS NOT NULL;