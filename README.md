# portfolio
Overview of my portfolio projects


====================================
EUROPEAN TEMPERATURE TREND PLOTTER
====================================

1. DESCRIPTION
--------------
This Python utility consists of a custom class designed to 
interact with the Open-Meteo Weather API (https://archive-api.open-meteo.com/v1/archive) 
to visualize historical monthly minimum and maximum temperature data for a given location over a given number of years
It does not process data for weather forecast in het future

The tool specifically fetches:
* Daily Maximum Temperature (°C) at a height of 2m above ground level
* Daily Mean Minimum Temperature (°C) at a height of 2m above ground level

It processes a given number (to be entered by user) consecutive years of historical temperature data for a 
specified location within Europe and generates a 
line plot using Matplotlib and seaborn

It processes the daily temperature data to a monthy mean value using pandas

Pleaase note that the requested time period should be limited to 30 years to avoid 
a bad request error of the API. 



2. REQUIREMENTS
---------------
To run this script, you need Python 3.x installed along with 
the following libraries:

- requests    (for API communication)
- pandas      (for data organization)
- matplotlib, searborn  (for generating the plots)
- datetime     (for performing actions on dates)
- json          (for storing API data in JSON format)

You can install these using pip:
pip install requests pandas matplotlib seaborn datetime json


3. SETUP & API KEY
------------------
This class does not require an API key from a the source website 

Please consult the historical weather API of Open-Meteo for more info:
https://open-meteo.com/en/docs/historical-weather-api


The class provides the necessary BASE_URL: https://archive-api.open-meteo.com/v1/archive


4. USAGE EXAMPLE
----------------
Below is a basic example of how to use the class in your 
own script:

    from temperature_data import TemperatureDataClient

    # Initialize the plotter
    client = TemperatureDataClient()

    #Fetching the data: example for city of Antwerp (longitude = 51.21, latitude = 4.15)
    #longitude and latitude are expressed in decimal geographical coordinates
    data = client.get_historical_temperature_data(51.21, 4.15, 2020, 2025)

    #Generate a monhtly mean plot for a European city for the given timespan (start_year, end_year)
    client.save_data_to_json(data, filepath_json)
    df_summary = client.process_historical_temperature_data(data)
    client.plot_and_save_historical_temperature_data(df_summary, filepath_graph, Antwerp, 2020, 2025)


This will result in a window displaying the monthly mean minimum and maximum temperature 
fluctuations from 2020 through 2025 for the city of Antwerp.


5. HOW IT WORKS
---------------
- Fetching: The class sends requests for 1825 days of data (in case of a 5 year span).
- Processing: It calculates the monthly average of the daily highs 
  and lows.
- Plotting: It uses a dual-line graph to show the gap 
  between monthly max and min temperatures over the 
  x-year span.


6. LICENSE
----------
Distributed under the MIT License. See LICENSE file for 
more information.


7. CONTACT
----------
Created by Jeroen Schotmans
GitHub: https://github.com/jschotmans/portfolio/tree/dev 

