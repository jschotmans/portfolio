
----------------------------------------------------------------------------
--- Template for calculated merge dataframe with adjusted price for inflation
-----------------------------------------------------------------------------

CREATE VIEW inflation_adjusted_prices (join of two source tables) AS
SELECT 
    e.*, 
    c.*
FROM clean_data_electricity_prices_us AS e
INNER JOIN CPIAUCSL_2001_to_2023 AS c 
    ON DATEFROMPARTS(e.[year], e.[month], 1) = DATEFROMPARTS(YEAR(c.observation_date), MONTH(c.observation_date), 1)



-------------------------------------------------------------------------------------
---Template for Data cleaning: Define which data should not be in operational dataset
--------------------------------------------------------------------------------------

CREATE VIEW inflation_adjusted_prices_valid_states_and_sectors AS
SELECT 
    e.*, 
    c.*
FROM clean_data_electricity_prices_us AS e
INNER JOIN CPIAUCSL_2001_to_2023 AS c 
    ON DATEFROMPARTS(e.[year], e.[month], 1) = DATEFROMPARTS(YEAR(c.observation_date), MONTH(c.observation_date), 1)
WHERE 
    -- Exclude non-states
    e.stateDescription NOT IN (
        'New England', 'Middle Atlantic', 'East North Central',
        'West North Central', 'South Atlantic', 'East South Central',
        'West South Central', 'Mountain', 'Pacific Contiguous',
        'Pacific Noncontiguous', 'U.S. Total', 'District of Columbia'
    )
    -- Exclude invalid sectors
    AND e.sectorName NOT IN ('all sectors', 'other')


