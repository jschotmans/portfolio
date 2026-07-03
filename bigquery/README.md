# GLOBAL WARMING ANALYZER

## 1. DESCRIPTION

This Python program consists of a custom class designed to 
interact with the Google BigQuery Public Data (NOAA GSOD dataset)
to visualize historical temperature trends for specific international airports.

The tool fetches historical weather station data, more specifically:
* Daily Mean Temperature data from the 'noaa_gsod' table

It processes a 40-year period (default 1980-2020) of historical temperature data for 
specified airport locations and returns following output:
1. **Regression plot:** view how temperature values evolve over time
2. **CSV table:** processed data in table format for further analysis

Originally, the temperature values are expressed in degrees Fahrenheit. The python program converts the temperature to degrees Celcius.
Futhermore, the Python program calculates a statistical significance (p-value) and correlation (R-squared)
to scientifically determine if a warming trend is present.

Please note that this tool requires a Google Cloud Platform account with 
access to BigQuery.


## 2. SETUP & CREDENTIALS
Unlike open APIs, this tool requires Google Cloud Authentication.

1. Google Cloud Project:
   Ensure you have a GCP Project ID and the BigQuery API is enabled.

2. Authentication:
   Your environment must be authenticated. You can use the gcloud SDK:
   $ gcloud auth application-default login

3. Configuration:
   This project uses a 'config.yaml' file to manage paths.

The full project structure is shown in the diagram below.

```text
bigquery/
├── __pycache__/             # Automatically generated Python bytecode (compiled files)
├── .vscode/                 # Editor-specific settings (debugger configs, linting, etc.)
├── example_output/          # Folder containing sample results
├── google_bigquery_data/    # Sub-package containing the core logic
│   ├── __pycache__/         # Compiled Python files for this sub-module
│   ├── __init__.py          # Marks this folder as a Python package
│   ├── config_loader.py     # Script to read and parse the config.yaml file
│   ├── logger_setup.py      # Sets up how errors and info are logged to application.log
│   ├── processor.py         # The main logic for processing the BigQuery data
│   └── temperature_client.py# Client for interacting with specific BigQuery table
├── processed_output/        # Destination folder where the final results are saved
├── application.log          # Text file containing runtime messages and error logs
├── config.yaml              # Application paths
├── input_data.py            # Dictionary with raw data inputs
├── main.py                  # The main entry point script that runs the entire program
├── README.md                # Project documentation and setup instructions
└── requirements.txt         # Project dependencies
```


## 3. USAGE EXAMPLE
The primary way to run the tool is via the main entry point:
```bash
python -m bigquery.main
```

Below is a basic example of how to use the class in your 
own script:
```python
import matplotlib.pyplot as plt
from bigquery.google_bigquery_data.temperature_client import TemperatureClient

# Initialize the client 
client = TemperatureClient(project_id='your-project-id': str) #enter your GCP project-id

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

![bigquery/example_output/graph_Chile.jpeg](example_output/graph_Chile.jpeg?raw=true)

## 4. HOW IT WORKS

- **Fetching:** The Python file `temperature_client.py` constructs parameterized SQL queries to extract 
  the temperature data for the specified time range from the BigQuery `noaa_gsod` table.
- **Processing:** The output from `temperature_client.py` is passed to `processor.py`, which assigns 
  application paths and necessary output formats. It filters for specific months, converts units 
  to Celsius, and handles missing data points using Pandas.
- **Analysis:** The private method `__data_plotter()` inside `temperature_client.py` uses the 
  `scipy` package to calculate the linear regression slope to determine if temperatures 
  are rising or falling.
- **Plotting:** The `__data_plotter()` method also utilizes the the `seaborn` package to draw a 
  regression line over the scatter plot of the temperature data.


## 5. LICENSE
Distributed under the MIT License.


## 6. CONTACT
Created by Jeroen Schotmans

GitHub: https://github.com/jschotmans/portfolio