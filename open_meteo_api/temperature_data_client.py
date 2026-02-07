#!/usr/bin/env

#Import necessary packages and modules
import requests
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from datetime import date
import json

#import modules and functions/classes concerning about APIs
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry



class TemperatureDataClient():
  """A client to interact with the Open-Meteo API"""

  BASE_URL = "https://archive-api.open-meteo.com/v1/archive"

  def __init__(self, timeout=(3.05, 5)):
    self.timeout = timeout
    self.session = self._path_session()



  def _path_session(self):
    """Internal method to configure the session with retry object"""

    session = requests.Session()
    retry_strategy = Retry(total = 3, status_forcelist = [400, 404, 405, 429, 500, 502, 504])

    api_adapter = HTTPAdapter(max_retries=retry_strategy)
    session.mount("https://", api_adapter) #safety measure: if you go to a secure website, perform the retry_strategy

    return session

  def get_historical_temperature_data(self, latitude, longitude, start_year, end_year):
    """retrieve historical daily minimum and maximum temperature data for given location and period"""

    params = {
          "latitude": latitude,
          "longitude": longitude,
          "start_date": f"{start_year}-01-01",
          "end_date": f"{end_year}-12-31",
          "daily": ["temperature_2m_max", "temperature_2m_min"],
          "timezone": "auto"
      }

    return self._make_request(params)

  def _make_request(self, params):
    """Internal helper method to to handle the request and error catching"""

    try:
        #performing an API request with a timeout parameter
        response = self.session.get(self.BASE_URL, params=params, timeout = self.timeout)
        response.raise_for_status() #if the request is unsuccesfull, an exception is raised
        temperature_data = response.json()  #reading the data into dictionary format

        return temperature_data

    except requests.exceptions.Timeout:
          print(f"The API request timed out.")
          return None #if there is a problem with the API call, None is returned

    except requests.exceptions.RequestException as err:
          print(f"An error: occured {err}.")
          return None #if there is a problem with the API call, None is returned

    except:
          print(f"An error occured. The API connection could not be established.")
          return None #if there is a problem with the API call, None is returned



  def save_data_to_json(self, data, filepath):
    """Method that saves the data to JSON file"""
      #---------------------------------------------------------------------------------------
      # writing eacht request to a separate JSON file to cache to data to a specific location
      # In this way you don't need to a each time an new request when consulting the data
      #This approach works only if it is no realtime data (static data)
      #--------------------------------------------------------------------------------------

    with open(filepath, 'w', encoding = 'utf-8') as f:
        #indent=4 keeps it readable, sort_keys keeps it organized
        json.dump(data, f, ensure_ascii = False, indent = 4)

    print(f"JSON file saved successfully.\n")



  def process_historical_temperature_data(self, data):
    """Method that processes the data in pandas dataframe"""

    #adding the data into a pandas dataframe, use the 'daily' key
    dataframe = pd.DataFrame(data["daily"])

    #renaming the column names of the dataframe
    dataframe = dataframe.rename(columns={'time': 'day', 'temperature_2m_max': 'max temperature', 'temperature_2m_min': 'min temperature'})

    #convert the day parameter (which is of type text/string) to a date object
    dataframe['day'] = pd.to_datetime(dataframe['day'])

    #adding a new column 'month to the dataframe' and renaming the months to their full name 'January', 'February',..
    dataframe['month'] = dataframe['day'].dt.strftime('%B')

    #defining month categories (for later)
    self.month_categories = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']

    #using the categorical function of pandas and sort_values function to sort the months in chronological order in stead of alphabetical order
    dataframe['month'] = pd.Categorical(dataframe['month'], categories=self.month_categories)
    dataframe = dataframe.sort_values(by='month')

    #adding new column called 'year' to the dataframe
    dataframe['year'] = dataframe['day'].dt.year

    #setting the day parameter to the index of the dataframe
    dataframe = dataframe.set_index('day')

    #calculating the mean min and max temperature for each month and year
    dataframe_mean_temperatures_period = dataframe.groupby(['month'], observed=True)[['max temperature', 'min temperature']].mean().reset_index()

    return dataframe_mean_temperatures_period



  def plot_and_save_historical_temperature_data(self, dataframe_mean_temperatures_period, filepath_graph, city_name, start_year, end_year):
    """Method that plots the processed historical temperatures"""
    #-----------------------------------------------------------
    #configuration of the graph with seaborn and mathplotlib
    #-----------------------------------------------------------

    #setting the size of the figure
    fig = plt.figure(figsize=(15, 8))

    #plotting of the mean of the monthly min and max air temperature for a given city for a given period: setting linestyle, marker and color
    sns.set_style('dark')
    sns.lineplot(data=dataframe_mean_temperatures_period, x = 'month', y = 'max temperature' , marker = 'o', color = 'red', linestyle = '--', label = 'maximum temperature')
    sns.lineplot(data=dataframe_mean_temperatures_period, x = 'month', y = 'min temperature' , marker = 'o', color = 'green', linestyle = '--', label = 'minimum temperature')


    # #adding temperature values to graph
    for index, row in dataframe_mean_temperatures_period.iterrows():
        month = row['month']

        value_max = row['max temperature']
        value_min = row['min temperature']


        #label for max temp (plt.text(x, y, string_text, alignment_options)
        plt.text(month, value_max + 1.0, f'{value_max:.1f}',ha='center', color='black' )
        #the number 1 sets the position of the value of each datapoint in the graph

        #label for min temp (plt.text(x, y, string_text, alignment_options)
        plt.text(month, value_min - 1.5, f'{value_min:.1f}',ha='center', color='black' )
        #the number 1 sets the position of the value of each datapoint in the graph


    plt.title(f'Monthly mean minimum and maximum air temperature for {city_name} ({start_year}-{end_year})', fontdict={'fontweight': 'bold'}) #adding a title in bold font
    plt.xlabel('Month')
    plt.ylabel('Temperature at 2 meters\n above ground (°C)')

    #Calculate the limits for a given city
    raw_min = dataframe_mean_temperatures_period['min temperature'].min()
    raw_max = dataframe_mean_temperatures_period['max temperature'].max()

    #create clean integer boundaries
    y_start = int(raw_min - 3)
    y_end = int(raw_max + 3)

    #ensure that the y_start always starts with an even number
    if y_start % 2 != 0 : y_start -= 1

    #set the view limits
    plt.ylim(y_start, y_end)

    #set the ticks (this places the numbers on y-axis)
    plt.yticks(range(int(dataframe_mean_temperatures_period['min temperature'].min() - 3), int(dataframe_mean_temperatures_period['max temperature'].max() + 3), 2)) #to maintain equal space on top of the graph
    plt.yticks(range(y_start, y_end, 2))

    #set the ticks (this places the numbers on x-axis)
    plt.xticks(self.month_categories)

    #configure the major grid (main lines)
    plt.grid(which='major', color = 'white', linestyle = '-', linewidth = 1)

    #configure the minor grid (secondary lines)
    #linestyle = ':' makes them dotted, alpha = 0.5 makes them semi-transparant
    plt.grid(which='minor', color = 'white', linestyle = ':', alpha = 0.5)

    # --- ADDING THE BORDER (SPINES) ---
    # 1. Get the current axes (the plot area)
    ax = plt.gca()

    # 2. Loop through all 4 spines (top, bottom, left, right) and customize them
    for spine in ax.spines.values():
        spine.set_visible(True)      # Make sure it is shown
        spine.set_linewidth(1.5)     # Thickness of the border
        spine.set_edgecolor('black') # Color of the border


    #save graph
    plt.savefig(filepath_graph, format = 'jpeg', dpi = 450, bbox_inches = 'tight')

    #this command needs always to be last: plotting the graph
    # plt.show()
    plt.close() #to close the graph and before starting to plot the next graph


if __name__ == '__main__':
   client = TemperatureDataClient()
   
