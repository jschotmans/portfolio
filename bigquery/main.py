#!/usr/bin/env

import matplotlib.pyplot as plt
import sys
import os

# --- Custom Imports ---
from google_bigquery_data.logger_setup import setup_logging
from google_bigquery_data.config_loader import load_config, get_project_root
from google_bigquery_data.temperature_client import TemperatureClient


# 1. Initialize Logging FIRST (so we can log any setup errors)
logger = setup_logging()

# 2. Load Configuration
config = load_config()
BASE_DIR = get_project_root()

logger.info("--- System Initialized ---")

# 3. Resolve Paths (Using the loaded config)
try:
    # Resolve output paths
    output_graphs = (BASE_DIR / config['paths']['output_path_graphs']).resolve()
    output_tables = (BASE_DIR / config['paths']['output_path_tables']).resolve()

    # Create directories
    output_graphs.mkdir(parents=True, exist_ok=True)
    output_tables.mkdir(parents=True, exist_ok=True)
    
    logger.info(f"Graphs will be saved to: {output_graphs}")
    logger.info(f"Tables will be saved to: {output_tables}")

except KeyError as e:
    logger.critical(f"Missing key in config.yaml: {e}")
    sys.exit(1)






#------MAIN execution--------

if __name__ == '__main__':

    locations = {'064510': ['Brussels International Airport', 'Belgium', '064510'],
                '476710': ['Tokyo International Airport', 'Japan', '476710'],
                '724050' : ['Washington D.C. International Airport', 'United States', '724050'],
                '430030': ['Bombay Santacruz Airport', 'India', '430030'],
                '947670': ['Sidney International Airport', 'Australia', '947670'],
                '642100': ['Kinshasa International Airport', 'Dem. Republic of Congo', '642100'],
                '837550': ['Rio de Janeiro International Airport', 'Brazil', '837550'],
                '855740': ['Santiago International Airport', 'Chile', '855740'],
                '040300' : ['Reykjavik International Airport', 'Iceland', '040300'],
                '688160' : ['Cape Town International Airport', 'South-Africa', '688160'],
                '444540' : ['Kathmandu International Airport', 'Nepal', '444540'],
                '716280' : ['Ottawa International Airport', 'Canada', '716280'],
                '623660' : ['Cairo International Airport', 'Egypt', '623660'],
                '967490' : ['Jakarta International Airport', 'Indonesia', '967490']
                }


    # Initialize the client (ensure Logging is set up previously)
    client = TemperatureClient(project_id='your-project-id') #Enter your project_id here

    # Add this message log to PROVE the loop is starting
    logger.info(f"Starting loop for {len(locations)} locations...")

    for value in locations.values():

        airport, country, station_id = value[0], value[1], value[2]

        try: 

            #------------
            #create graph 
            #------------

            graph = client.visualize_trend(
                month = 2, start_year = 1980, end_year = 2020, 
                station_id = station_id, airport = airport, 
                country = country)

            #define file name
            graph_name = f'graph_{country}.jpeg'
            graph_path = output_graphs / graph_name

            #save the file
            plt.savefig(graph_path, format ='jpeg', dpi= 300)
            plt.close()


            #-------------
            #export table 
            #-------------

            table = client.export_data_table(
                month = 2, start_year = 1980, end_year = 2020,
                station_id = station_id, airport = airport,
                country = country)

            #define file name
            table_name = f'table_{country}.csv'
            table_path = output_tables / table_name

            #save the file
            table.to_csv(table_path, index= False)
        
        except Exception as e:
            # Captures the error in the log file but continues to the next country
            logger.error(f"Failed to process {country}: {e}", exc_info=True)

    logger.info("--- Program Finished ---")



