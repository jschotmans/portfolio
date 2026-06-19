
-----------------------------------------------------
--- Template for creation indexes on certain columns
-----------------------------------------------------

-- Index the columns used for filtering (State and Sector)
CREATE INDEX idx_state ON clean_data_electricity_prices_us (stateDescription);
CREATE INDEX idx_sector ON clean_data_electricity_prices_us (sectorName);

-- Index the columns used for Joining (Year and Month)
-- These are usually critical for performance in time-series data
CREATE INDEX idx_year_month ON clean_data_electricity_prices_us (year, month);
CREATE INDEX idx_cpi_date ON CPIAUCSL_2001_to_2023 (year, month);

