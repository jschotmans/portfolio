-------------------------------------------------------------------------------------
---Template for Data cleaning: Define which data should not be in operational dataset
--------------------------------------------------------------------------------------

CREATE VIEW vw_inflation_adjusted_prices_valid_states_and_sectors AS
SELECT 
    A.*, 
    B.*
FROM clean_data_electricity_prices_us AS A
INNER JOIN CPIAUCSL_2001_to_2023 AS B
    ON DATEFROMPARTS(A.[year], A.[month], 1) = DATEFROMPARTS(YEAR(B.observation_date), MONTH(B.observation_date), 1)
WHERE 
    -- Exclude non-states
    A.stateDescription NOT IN (
        'New England', 'Middle Atlantic', 'East North Central',
        'West North Central', 'South Atlantic', 'East South Central',
        'West South Central', 'Mountain', 'Pacific Contiguous',
        'Pacific Noncontiguous', 'U.S. Total', 'District of Columbia'
    )
    -- Exclude invalid sectors
    AND A.sectorName NOT IN ('all sectors', 'other')
