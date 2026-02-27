#!/usr/bin/env

#-------------------------------
# import of modules and packages
#-------------------------------
import pandas as pd
import seaborn as sns
import logging
import matplotlib.pyplot as plt
from scipy import stats
from google.cloud import bigquery
from google.api_core import exceptions

# Get the logger configuration from main.py
logger = logging.getLogger(__name__)


#-------------------------------
# define class TemperatureClient
#-------------------------------

class TemperatureClient():
  def __init__(self, 
               project_id, 
               project_name = 'bigquery-public-data'):
    self.project_id = project_id
    self.project_name = project_name
    self.start_year = None
    self.end_year = None
    self.station_id = None
    self.city_name = None



  def visualize_trend(self, 
                      month: int, 
                      start_year: int, 
                      end_year: int, 
                      station_id: str, 
                      airport: str, 
                      country: str):

     # -------------------------
    # 1. Save arguments to SELF
    # --------------------------
    self.month = month #input as interger number (1: January, 12: December)
    self.start_year = start_year
    self.end_year = end_year
    self.station_id = station_id
    self.airport = airport
    self.country = country



    #step to ensure that month is parsed in right format for SQL
    try:
      if self.month <= 9:
        self.month = '0' + str(self.month)
      else:
        self.month = str(self.month)

    except Exception as e:
      print(f'An error ocurred by converting the month argument to a string type: {e}.')

    # -----------------
    # 2. The Query part
    # ------------------

    try:
      #Create a local client inside the method instead of on class level (to prevent picling errors)
      client = bigquery.Client(project=self.project_id)

    # 1. Build the list of sub-queries using Python
      query_parts = []

      for year in range(self.start_year, self.end_year+1):
        # Select ONLY the columns you need to keep the scan cost low
        part = f"""
        SELECT year, mo, da, temp
        FROM `{self.project_name}.noaa_gsod.gsod{year}`
        WHERE stn = '{self.station_id}' AND mo = '{self.month}' AND 
        temp < 999.9 # Vital safety check for missing data
        """
        query_parts.append(part)

      # 2. Join them all with UNION ALL (= concatenate columns vertically)
      combined_query = " WITH all_years AS (" + " UNION ALL ".join(query_parts) + ")"

      # 3. Add the ranking logic on top of the combined data
      final_query = combined_query + """
      SELECT
          year, mo AS month, da AS day, temp,
          ROUND((temp - 32) * 5/9, 1) AS temp_celsius
      FROM all_years
      QUALIFY ROW_NUMBER() OVER(PARTITION BY year ORDER BY temp DESC) = 1
      ORDER BY year
      """

      
      # 4a. Set a quota of data to be scanned
      safe_config = bigquery.QueryJobConfig(maximum_bytes_billed=10**10)
      query_job = client.query(final_query, job_config=safe_config)

        # 4b. Run the query and convert it to pd.DataFrame
      raw_df = query_job.to_dataframe()

            # 5. create a pandas DataFrame that contains every year 
      # Some years might have fallen out if the query result for that year is empty
      # The code line below keeps all years within scope
      all_years_df = pd.DataFrame({'year': [str(y) for y in range(self.start_year, self.end_year+1)]})


      # 6. Merge the results onto this complete list
      # 'how=left' ensures all years from self.start_year to self.end_year exist, even if raw_df is missing them
      main_df = pd.merge(all_years_df, raw_df, on='year', how='left')

      # 7 if a certain year is not present, there are no month/day. This must be handled carefully with the date creation
      # Let's use errors='coerce' so the year becomes "NaT" (Not a Time) instead of crashing
      main_df['date'] = pd.to_datetime(main_df[['year','month', 'day']], errors='coerce')

      # 8. Selecting the necessary columns and set year column as integer
      main_df = main_df[['date', 'year', 'temp_celsius']]
      main_df['year'] = main_df['year'].astype(int)


    # -----------------------------------------
    # 3. call the private method __plot_data()
    # -----------------------------------------

      self.__data_plotter(main_df)


    except exceptions.BadRequest as e:
        print(f'An error occured: The query was blocked to prevent unexpected costs: {e}.')
    
    except exceptions.BadGateway as e:
        print(f'An error occured: SQL Syntax or Bad Request Error: {e}).')

    except Exception as e:
      # .error() signals something went wrong
    # exc_info=True adds the full technical error trace to the file automatically
      logger.error(f"Failed to visualize {self.country}: {e}", exc_info=True)

      



  def export_data_table(self, 
                        month: int, 
                        start_year: int, 
                        end_year: int, 
                        station_id: str, 
                        airport: str, 
                        country: str) -> pd.DataFrame:
    """
    Fetches the warmest daily mean temperature data for a given month (in specific time range) 
    from BigQuery and returns it as a DataFrame.

    Args:
            month (int): The month to analyze (1-12).
            start_year (int): The starting year for the historical range.
            end_year (int): The ending year.
            station_id (str): The stn station ID from table gsod{YEAR}.
            airport (str): The name of the airport where the weather station is located.
            country (str): The name of the country.

    Returns:
            pd.DataFrame: A dataframe containing columns ['date', 'year', 'temp_celsius'].
                          Returns empty DataFrame if no data found.
        
    Raises:
            Error: An error is logged in logging file if data table could not be exported.
     """

    logger.info(f"Processing table for {self.country}...\n")

    # -------------------------
    # 1. Save arguments to SELF
    # --------------------------
    self.month = month #input as interger number (1: January, 12: December)
    self.start_year = start_year
    self.end_year = end_year
    self.station_id = station_id
    self.airport = airport
    self.country = country


    try:
    #step to ensure that month is parsed in right format for SQL
      if self.month <= 9:
        self.month = '0' + str(self.month)
      else:
        self.month = self.month
    
    except Exception as e:
      print(f'An error ocurred by converting the month argument to a string type: {e}.')
    
    # -----------------
    # 2. The Query part
    # ------------------

    try:
      #Create a local client inside the method instead of on class level (to prevent picling errors)
      client = bigquery.Client(project=self.project_id)

    # 1. Build the list of sub-queries using Python
      query_parts = []

      for year in range(self.start_year, self.end_year+1):
        # Select ONLY the columns you need to keep the scan cost low
        part = f"""
        SELECT year, mo, da, temp
        FROM `{self.project_name}.noaa_gsod.gsod{year}`
        WHERE stn = '{self.station_id}' AND mo = '{self.month}' AND 
        temp < 999.9 # Vital safety check for missing data
        """
        query_parts.append(part)

      # 2. Join them all with UNION ALL
      combined_query = " WITH all_years AS (" + " UNION ALL ".join(query_parts) + ")"

      # 3. Add the ranking logic on top of the combined data
      final_query = combined_query + """
      SELECT
          year, mo AS month, da AS day, temp,
          ROUND((temp - 32) * 5/9, 1) AS temp_celsius
      FROM all_years
      QUALIFY ROW_NUMBER() OVER(PARTITION BY year ORDER BY temp DESC) = 1
      ORDER BY year
      """

      
      # 4a. Set a quota of data to be scanned
      safe_config = bigquery.QueryJobConfig(maximum_bytes_billed=10**10)
      query_job = client.query(final_query, job_config=safe_config)

        # 4b. Run the query and convert it to pd.DataFrame
      raw_df = query_job.to_dataframe()

            # 5. create a pandas DataFrame that contains every year 
      # Some years might have fallen out if the query result for that year is empty
      # The code line below keeps all years within scope
      all_years_df = pd.DataFrame({'year': [str(y) for y in range(self.start_year, self.end_year+1)]})


      # 6. Merge the results onto this complete list
      # 'how=left' ensures all years from self.start_year to self.end_year exist, even if raw_df is missing them
      main_df = pd.merge(all_years_df, raw_df, on='year', how='left')

      # 7 if a certain year is not present, there are no month/day. This must be handled carefully with the date creation
      # Let's use errors='coerce' so the year becomes "NaT" (Not a Time) instead of crashing
      main_df['date'] = pd.to_datetime(main_df[['year','month', 'day']], errors='coerce')

      # 8. Selecting the necessary columns and set year column as integer
      main_df = main_df[['date', 'year', 'temp_celsius']]
      main_df['year'] = main_df['year'].astype(int)

      # --------------------------
      # 3. return final dataframe
      # --------------------------

      return main_df


    except exceptions.BadRequest as e:
        print(f'An error occured: The query was blocked to prevent unexpected costs: {e}.')
    
    except exceptions.BadGateway as e:
        print(f'An error occured: SQL Syntax or Bad Request Error: {e}).')

    except Exception as e:
    # .error() signals something went wrong
    # exc_info=True adds the full technical error trace to the file automatically
      logger.error(f"Failed to export data table {self.country}: {e}", exc_info=True)
      print(f'An unexpected error occured: {e}.')
        


  def __data_plotter(self, 
                     main_df: pd.DataFrame):
    
    """
    Plots the warmest daily mean temperature data for a given month in a specific time range .

    Args:
            pd.DataFrame: This method is uses the DataFrame of self.trend_vizualize().

    Returns:
            A regression plot between 'year' and 'temp_celsius' variables.
        
    Raises:
            Error: An error is logged in logging file if graph could not be visualized.
    """

    #------------------------
    # Method to plot the data
    #-----------------------

    try:

      logger.info(f"Processing graph for {self.country}...\n")

     # 0. drop NaN values of temp_celsius column before processing calculating statistics
      cleaned_main_df = main_df.dropna(subset=['temp_celsius'])

      # 1. Calculate the Linear Regression math
      # This returns slope, intercept, r_value (correlation coefficient), p-value (statistcally significance) and standard error of slope
      # Here, the slope, intercept and std_err are not used, so there are displayed by underscore sign (_)
      slope, _, r_value, p_value, _  = stats.linregress(cleaned_main_df['year'], cleaned_main_df['temp_celsius'])
      slope_decade = slope * 10

      # Calculate R-squared (which is simply r_value squared)
      r_squared = r_value**2

      # 2. Set the visual style
      sns.set_theme(style="whitegrid")

      # 3. Create the plot: seaborn can handle NaN values (temp_celcius in main_df)
      plt.figure(figsize=(12, 6))
      sns.regplot(data=main_df, x='year', y='temp_celsius',
                  scatter_kws={'s': 50, 'alpha': 0.6},
                  line_kws={'color': 'red'})

      # 4. Add labels and title (main_df['date'].dt.strftime('%B').iloc[0] --> name of the month)
      plt.title(f'Trend of Warmest {main_df['date'].dt.strftime('%B').iloc[-1]} Day ({self.start_year}-{self.end_year})\nWeather Station at {self.airport} ({self.country})', 
                fontsize=15, fontdict={'weight': 'bold'})
      plt.xlabel('Year', fontsize=12)
      plt.ylabel('Temperature (°Celsius)', fontsize=12)


      # 5. Add the R² text box 
      # Use LaTeX formatting (the $ symbols) to make the '2' a superscript
      # Use the p-value to prove the trend is real (statisically significant)
      # If p_value < 0.05, you can officially say there is a statistically significant warming trend.
      stats_text = stats_text = f"$R^2 = {r_squared:.3f}$\n$p = {p_value:.4f}$\nTemp trend: {slope_decade:+.3f} °C / 10 year"
      plt.text(0.01, 0.87, stats_text,
              transform=plt.gca().transAxes,
              fontsize=12, fontweight = 'regular',
              bbox=dict(facecolor='white', alpha=0.8, edgecolor='gray'))


      # 6. Add the source text box (Bottom Right corner)
      source_text = "source: google bigquery public data - dataset: noaa_gsod"

      # Add the text box
      # x=0.98 (98% to the right), y=0.05 (5% from the bottom)
      plt.text(0.98, 0.05, source_text,
              transform=plt.gca().transAxes,
              fontsize=9,
              color='gray',
              style='italic',
              horizontalalignment='right',
              verticalalignment='bottom',
              bbox=dict(facecolor='white', alpha=0.7, edgecolor='none')) # Adds a subtle white background

      plt.tight_layout()

    except Exception as e:
      # .error() signals something went wrong
      # exc_info=True adds the full technical error trace to the file automatically
      logger.error(f"Failed to visualize {self.country}: {e}", exc_info=True)




if __name__ == '__main__':
  client = TemperatureClient()