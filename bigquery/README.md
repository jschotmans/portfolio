# GLOBAL WARMING TREND ANALYZER

## 1. DESCRIPTION

This Python program consists of a custom class designed to 
interact with the Google BigQuery Public Data (NOAA GSOD dataset)
to visualize historical temperature trends for specific international airports.

The tool specifically fetches:
* Daily Mean Temperature data (converted from Fahrenheit to Celsius)
* Historical weather station data from the 'noaa_gsod' table

It processes a 40-year period (default 1980-2020) of historical data for 
specified airport locations and generates:
1. A linear regression trend plot using Matplotlib and Seaborn
2. A processed CSV data table for further analysis

It calculates statistical significance (p-value) and correlation (R-squared)
to scientifically determine if a warming trend is present.

Please note that this tool requires a Google Cloud Platform account with 
access to BigQuery.


## 2. REQUIREMENTS
To run this script, you need Python 3.8+ installed along with 
the following libraries:

- google-cloud-bigquery  (for database interaction)
- pandas                 (for data manipulation)
- matplotlib, seaborn    (for generating the plots)
- scipy                  (for statistical linear regression)
- pyyaml                 (for configuration management)
- db-dtypes              (required for BigQuery pandas support)

You can install these using pip:
pip install google-cloud-bigquery pandas matplotlib seaborn scipy pyyaml db-dtypes


## 3. SETUP & CREDENTIALS
Unlike open APIs, this tool requires Google Cloud Authentication.

1. Google Cloud Project:
   Ensure you have a GCP Project ID and the BigQuery API is enabled.

2. Authentication:
   Your environment must be authenticated. You can use the gcloud SDK:
   $ gcloud auth application-default login

3. Configuration:
   This project uses a 'config.yaml' file to manage paths and settings.
   Ensure this file exists in the root directory with the following structure:
   
   paths:
     input_path: "data/input"
     output_path_graphs: "processed_output/graphs"
     output_path_tables: "processed_output/tables"
   gcp:
     project_id: "your-project-id"


## 4. USAGE EXAMPLE
The primary way to run the tool is via the main entry point:
```bash
python main.py
```

Below is a basic example of how to use the class in your 
own script:
```python
import matplotlib.pyplot as plt
from google_bigquery_data.temperature_client import TemperatureClient

# Initialize the client (ensure Logging and Paths are set up previously)
client = TemperatureClient(project_id='your-project-id')

# Example parameters
station_id = '855740' # Santiago International Airport
country = 'Chile'

# 1. Generate and save the trend graph
# This visualizes the warmest day of February from 1980 to 2020
graph = client.visualize_trend(
    month=2, 
    start_year=1980, 
    end_year=2020, 
    station_id=station_id, 
    airport='Santiago International Airport', 
    country=country
    )

# Save graph
plt.savefig(graph_path, format = 'jpeg', dpi= 300)

# 2. Export the underlying data
df = client.export_data_table(
    month=2, 
    start_year=1980, 
    end_year=2020, 
    station_id=station_id, 
    airport='Santiago International Airport', 
    country=country
    )

# Save to CSV
df.to_csv('chile_data.csv', index=False)
```

This will result in a JPEG graph showing the temperature trend with 
statistical annotations (R^2 and p-value) and a clean CSV file.

This is an example output of a JPEG graph showing the temperature trend

![bigquery/processed_output/graphs/graph_Chile.jpeg](processed_output/graphs/graph_Chile.jpeg?raw=true)

## 5. HOW IT WORKS
- Fetching: The class constructs parameterized SQL queries to extract 
  specific weather station data from the BigQuery 'noaa_gsod' tables.
- Processing: It filters for specific months, converts units to Celsius, 
  and handles missing data points using Pandas.
- Analysis: It uses Scipy to calculate the linear regression slope 
  to determine if temperatures are rising or falling.
- Plotting: It uses Seaborn to draw a regression line over the 
  scatter plot of annual temperature data.


## 6. LICENSE
Distributed under the MIT License.


## 7. CONTACT
Created by Jeroen Schotmans

GitHub: https://github.com/jschotmans/portfolio