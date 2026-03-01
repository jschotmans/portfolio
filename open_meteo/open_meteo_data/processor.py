#!/usr/bin/env

import sys
from fpdf import FPDF

# --- Custom Imports ---
from datetime import date
from open_meteo_data.logger_setup import setup_logging
from open_meteo_data.config_loader import load_config, get_project_root
from open_meteo_data.weather_data_client import WeatherDataClient


def processor(locations):
    
    # 1. Initialize Logging FIRST (so we can log any setup errors)
    logger = setup_logging()

    # 2. Load Configuration
    config = load_config()
    BASE_DIR = get_project_root()

    logger.info("--- System Initialized ---")

    # 3. Resolve Paths (Using the loaded config)
    try:
        # Resolve output paths
        output_tables = (BASE_DIR / config['paths']['output_path_tables']).resolve()
        output_graphs = (BASE_DIR / config['paths']['output_path_graphs']).resolve()
        output_tables_and_graphs = (BASE_DIR / config['paths']['output_path_tables_and_graphs']).resolve()
        

        # Create directories
        output_tables.mkdir(parents=True, exist_ok=True)
        output_graphs.mkdir(parents=True, exist_ok=True)
        output_tables_and_graphs.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Weather forecast tables will be saved to: {output_tables}")
        logger.info(f"Weather forecast graphs will be saved to: {output_graphs}")
        logger.info(f"Weather forecast tables and graphs will be saved to: {output_tables_and_graphs}")

    except Exception as e:
        logger.critical(f"Missing key in config.yaml: {e}")
        sys.exit(1)




    # 4. Initialize the client (ensure Logging is set up previously)
    client = WeatherDataClient() 

    # Add this message log to PROVE the loop is starting
    logger.info("".center(80, '-'))
    logger.info(f"Collecting weather data for {len(locations)} locations...")
    logger.info("".center(80, '-'))

    for value in locations.values():

        city, latitude, longitude = value[0], value[1], value[2]

        try: 

            client.data_retrieval(city, latitude, longitude)

            #-----------------------------
            #create weekly forecast report 
            #-----------------------------

            #retrieve weekly forecast report
            table_report = client.generate_weekly_forecast_report_pdf()

            #define file name
            table_name = f'weather_table_{city}_generated_on_{date.today()}.pdf'
            table_path = output_tables / table_name

            #save the file
            table_report.output(table_path)


            #-----------------------------
            #create hourly forecast report 
            #-----------------------------

            #retrieve hourly forecast report
            graph_report = client.generate_hourly_forecast_report_pdf(ndays=7)

            #define file name
            graph_name = f'weather_graph_{city}_generated_on_{date.today()}.pdf'
            graph_path = output_graphs / graph_name

            #save the file
            graph_report.output(graph_path)


            #----------------------------------------
            #create weekly and hourly forecast report 
            #----------------------------------------

            #retrieve full (weekly and hourly) forecast report
            full_report = client.generate_full_forecast_report_pdf(ndays=7)

            #define file name
            table_and_graph_name = f'weather_report_{city}_generated_on_{date.today()}.pdf'
            table_and_graph_path = output_tables_and_graphs / table_and_graph_name

            #save the file
            full_report.output(table_and_graph_path)


        
        except Exception as e:
            # Captures the error in the log file but continues to the next country
            logger.error(f"Failed to process weather data for {city}: {e}", exc_info=True)

    logger.info("--- Program Finished ---")
