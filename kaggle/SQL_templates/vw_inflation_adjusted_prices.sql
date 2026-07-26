
----------------------------------------------------------------------------
--- Template for calculated merge dataframe with adjusted price for inflation
-----------------------------------------------------------------------------

-- (join of two source tables)
CREATE VIEW vw_inflation_adjusted_prices AS
SELECT 
    A.*, 
    B.*
FROM clean_data_electricity_prices_us AS A
INNER JOIN CPIAUCSL_2001_to_2023 AS B
    ON DATEFROMPARTS(A.[year], A.[month], 1) = DATEFROMPARTS(YEAR(B.observation_date), MONTH(B.observation_date), 1)
