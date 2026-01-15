#!/usr/bin/env
import os
from sys import path
from time import sleep

if "/Users/jeroen/Desktop/OpenEGD/2_associate_level/2026/portfolio" not in path:
    path.append("/Users/jeroen/Desktop/OpenEGD/2_associate_level/2026/portfolio")

from temperature_data import WeatherDataClient

#specify the desired period fro perform an API request
start_year = 1990
end_year = 2020


city_dict = {'Belgium': ['Antwerp', 51.21, 4.15 ],
             'Germany' : ['Berlin', 52.51, 13.40],
             'Poland': ['Warsaw', 52.22, 21.00],
             'Ukraine': ['Kiev', 50.44, 30.53],
             'Italy': ['Rome', 41.91, 12.53],
             'Greece': ['Athens', 38.00, 23.71],
              'Iceland' : ['Reykjavik', 64.14, 21.94],
             'Norway': ['Oslo', 59.91, 10.72],
             'Portugal': ['Lisbon', 38.72, 9.14],
             'Spain': ['Madrid', 40.41, 3.70]
             }

#create a folder if it doesn't exist
os.makedirs("/Users/jeroen/Desktop/OpenEGD/2_associate_level/2026/portfolio/output/json_files", exist_ok = True)


#for loop to loop over the dictionary input data
for value in city_dict.values():

    city_name = value[0]
    latitude = value[1]
    longitude = value[2]

    print(f"\nprocessing data of {city_name}..\n")

    filepath_json = f"/Users/jeroen/Desktop/OpenEGD/2_associate_level/2026/portfolio/output/json_files/mean_monthly_temperature_{city_name}_{start_year}_{end_year}.json"
    filepath_graph = f"/Users/jeroen/Desktop/OpenEGD/2_associate_level/2026/portfolio/output/mean_monthly_temperature_{city_name}_{start_year}_{end_year}.jpeg"

    #1. Initialize the client
    client = WeatherDataClient()

    #2. Fetching the data
    data = client.get_historical_temperature_data(latitude, longitude, start_year, end_year)

    #3. Processing the data if data is not None
    if data is not None:
        client.save_data_to_json(data, filepath_json)
        df_summary = client.process_historical_temperature_data(data)
        client.plot_and_save_historical_temperature_data(df_summary, filepath_graph, city_name, start_year, end_year)

        print(f"waiting 25 seconds to perform new API request.\n")
        print("".center(50, "-"))
        sleep(25)

    else:
        print(f"Data processing of {city_name} failed through a problem with API call.")

print('\nall data is processed successfully.')
