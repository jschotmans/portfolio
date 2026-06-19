----------------------------------------------------------
--- Template for rename a view table in Azure SQL database
----------------------------------------------------------

-- Syntax: EXEC sp_rename '[CurrentName]', 'NewName'
EXEC sp_rename '[inflation_adjusted_prices (join of two source tables)]', 'inflation_adjusted_prices_join_of_source_tables';






