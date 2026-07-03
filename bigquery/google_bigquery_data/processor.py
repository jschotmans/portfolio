#!/usr/bin/env

import matplotlib.pyplot as plt
import sys

# --- Custom Imports ---
from bigquery.google_bigquery_data.logger_setup import setup_logging
from bigquery.google_bigquery_data.config_loader import load_config, get_project_root
from bigquery.google_bigquery_data.temperature_client import TemperatureClient


# Processor function collects all subcomponents and is called by main.py
def processor(locations: dict, 
              your_project_id: str):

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



    # Initialize the client (ensure Logging is set up previously)
    client = TemperatureClient(project_id=your_project_id) #your GCP project_id

    # Add this message log to PROVE the loop is starting
    logger.info(f"Starting loop for {len(locations)} locations...")

    for value in locations.values():

        airport, country, station_id = value[0], value[1], value[2]

        try: 

            #------------
            #create graph 
            #------------

            graph = client.visualize_trend(
                month = 2, 
                start_year = 1980, 
                end_year = 2020, 
                station_id = station_id, 
                airport = airport, 
                country = country
                )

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
                month = 2, 
                start_year = 1980, 
                end_year = 2020,
                station_id = station_id, 
                airport = airport,
                country = country
                )

            #define file name
            table_name = f'table_{country}.csv'
            table_path = output_tables / table_name

            #save the file
            table.to_csv(table_path, index= False)
        
        except Exception as e:
            # Captures the error in the log file but continues to the next country
            logger.error(f"Failed to process {country}: {e}", exc_info=True)

    logger.info("--- Program Finished ---")


if __name__ == '__main__':

    location = {'064510': 
                ['Brussels International Airport', 'Belgium', '064510']}

    engine = processor(locations=location, 
                       your_project_id='your-GCP-project-id' #GCP project-id
                       ) 