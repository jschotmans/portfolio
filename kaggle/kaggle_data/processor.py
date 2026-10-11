#!/usr/bin/env
import sys
from datetime import date

# --- Custom Imports ---
from kaggle.kaggle_data.logger_setup import setup_logging
from kaggle.kaggle_data.config_loader import load_config, get_project_root
from kaggle.kaggle_data.connect_to_az_sql_db import get_azure_sql_data
from kaggle.kaggle_data.electricity_price_analyzer import ElectricityPriceAnalyzer


def processor_interannual_trend(chosen_state: str):
    
    # 1. Initialize Logging FIRST (so we can log any setup errors)
    logger = setup_logging()

    # 2. Load Configuration
    config = load_config()
    BASE_DIR = get_project_root()

    logger.info("--- System Initialized ---")

    # 3. Resolve Paths (Using the loaded config)
    try:
        # Resolve output paths
        output_interannual_trend = (BASE_DIR / config['paths']['output_path_interannual']).resolve()
        
        # Create directories
        output_interannual_trend.mkdir(parents=True, exist_ok=True)
        

    except Exception as e:
        logger.exception(f"Missing key in config.yaml: {e}")
        raise


    # 4. Initialize the analyzer (ensure Logging is set up previously)
    sql_df = get_azure_sql_data()
    if sql_df is None:
        raise ValueError("no data fetched from database")
    analyzer = ElectricityPriceAnalyzer(sql_df) 

    # Add this message log to PROVE the loop is starting
    logger.info("".center(80, '-'))
    logger.info(f"Collecting interannual electricity price data for {chosen_state}")
    logger.info("".center(80, '-'))

    try: 

        #-----------------------------
        #create interannual line graph
        #-----------------------------

        #retrieve interannual line graph
        fig = analyzer.interannual_trend(chosen_state)

        #define file name
        line_graph_name = f'line_graph_{chosen_state}_generated_on_{date.today()}.pdf'
        line_graph_path = output_interannual_trend / line_graph_name

        #save the file
        fig.savefig(line_graph_path)

        return line_graph_path, fig #return line_graph_path and fig so streamlit_app knows where to find it

        
    except Exception as e:
        # Captures the error in the log file 
        logger.exception(f"Failed to process the interannual electricity price data for {chosen_state}: {e}", exc_info=True)
        raise

    finally:
        logger.info("--- Program Finished ---")


def processor_interseasonal_trend(chosen_state: str,
                                  chosen_sector: str):
    
    # 1. Initialize Logging FIRST (so we can log any setup errors)
    logger = setup_logging()

    # 2. Load Configuration
    config = load_config()
    BASE_DIR = get_project_root()

    logger.info("--- System Initialized ---")

    # 3. Resolve Paths (Using the loaded config)
    try:
        # Resolve output paths
        output_intersasonal_trend = (BASE_DIR / config['paths']['output_path_interseasonal']).resolve()
        

        # Create directories
        output_intersasonal_trend.mkdir(parents=True, exist_ok=True)


    except Exception as e:
        logger.exception(f"Missing key in config.yaml: {e}")
        raise


    # 4. Initialize the analyzer (ensure Logging is set up previously)
    sql_df = get_azure_sql_data()
    if sql_df is None:
        raise ValueError("no data fetched from database")
    analyzer = ElectricityPriceAnalyzer(sql_df) 

    # Add this message log to PROVE the loop is starting
    logger.info("".center(80, '-'))
    logger.info(f"Collecting interseasonal electricity price data for {chosen_state} ({chosen_sector} sector)")
    logger.info("".center(80, '-'))


    try: 

        #-----------------------------
        #create interseasonal heatmap
        #-----------------------------

        #retrieve interseasonal heatmap
        fig = analyzer.interseasonal_trend(chosen_state, chosen_sector)

        #define file name
        heatmap_name = f'heatmap_{chosen_state}_generated_on_{date.today()}.pdf'
        heatmap_path = output_intersasonal_trend / heatmap_name

        #save the file
        fig.savefig(heatmap_path)

        return heatmap_path, fig #return heatmap_path and fig so streamlit_app knows where to find it

        
    except Exception as e:
        # Captures the error in the log file 
        logger.exception(f"Failed to interseasonal electricity price data for {chosen_state} ({chosen_sector} sector): {e}", exc_info=True)
        raise

    finally:
        logger.info("--- Program Finished ---")


def processor_state_ranking(chosen_year: int,
                            chosen_sector: str):
    
    # 1. Initialize Logging FIRST (so we can log any setup errors)
    logger = setup_logging()

    # 2. Load Configuration
    config = load_config()
    BASE_DIR = get_project_root()

    logger.info("--- System Initialized ---")

    # 3. Resolve Paths (Using the loaded config)
    try:
        # Resolve output paths
        output_state_ranking = (BASE_DIR / config['paths']['output_path_state_ranking']).resolve()
        

        # Create directories
        output_state_ranking.mkdir(parents=True, exist_ok=True)
        

    except Exception as e:
        logger.exception(f"Missing key in config.yaml: {e}")
        raise

    # 4. Initialize the analyzer (ensure Logging is set up previously)
    sql_df = get_azure_sql_data()
    if sql_df is None:
        raise ValueError("no data fetched from database")
    analyzer = ElectricityPriceAnalyzer(sql_df) 

    # Add this message log to PROVE the loop is starting
    logger.info("".center(80, '-'))
    logger.info(f"Collecting state ranking electricity price data for {chosen_year} ({chosen_sector} sector)")
    logger.info("".center(80, '-'))

    try: 

        #-----------------------------
        #create state ranking barchart
        #------------------------------

        #retrieve state ranking barchart
        fig = analyzer.state_ranking(chosen_year, chosen_sector)

        #define file name
        barchart_name = f'barchart_{chosen_year}_generated_on_{date.today()}.pdf'
        barchart_path = output_state_ranking / barchart_name

        #save the file
        fig.savefig(barchart_path)

        return barchart_path, fig #return barchart_path and fig so streamlit_app knows where to find it

        
    except Exception as e:
        # Captures the error in the log file but continues to the next country
        logger.exception(f"Failed to state ranking electricity price data for {chosen_year} ({chosen_sector} sector):", exc_info=True)
        raise

    finally:
        logger.info("--- Program Finished ---")


if __name__ == '__main__':
  
  #test data

  interannual_graph = processor_interannual_trend(chosen_state = 'Alabama')
  
  interseasonal_heatmap = processor_interseasonal_trend(chosen_state = 'Arkansas',
                                                        chosen_sector = 'commercial'
                                                        )
  
  state_ranking_barchart = processor_state_ranking(chosen_year = 2017,
                                                   chosen_sector = 'residential'
                                                    )
