# US Electricity Price Analytics: An End-to-End Data Pipeline & Visualization Tool

## 1. DESCRIPTION
This cloud-native web application enables a user to explore and gain insights into historical Electricity Price data across the United States from 2001 to 2023.

Real Prices are calculated to adjust for inflation so a meaningful comparison can be made. The Real Price is expressed in 2023 US Dollars. 

Following columns are used from the primary data:

```mermaid
graph LR
    subgraph Primary Data
        A[year]
        B[month]
        C[stateDescription]
        D[sectorName]
    end

    subgraph SQL Template Calculations
        E[[average nominal price per kwh]]
        F[[average real price per kwh]]
    end

    A & B & C & D --> Output
    E & F --> Output
    Output(Final Relational Dataset)
```

These parameters are processed into three different graph reports:

1. **Line graph:** view how electricity prices have changed year-by-year for a specific state.
2. **Heatmap:** analyze price fluctuations across different months to identify seasonal patterns for a specific state/sector combination.
3. **Barchart:** compare all 50 states for a specific year and sector to see which had the highest/lowest price changes compared to the base year 2023.

*Note on barchart: The transportation sector is not available for each state. If the user chooses the transportation sector in the barchart visualization, the resulting graph will contain less than 50 states.*

*Note: The primary dataset contains data until January 2024. However, because the barchart calculates the mean yearly average difference against a fixed base year (2023), data from January 2024 was excluded to maintain a consistent yearly timeframe.*

## 2. INFRASTRUCTURE AND KEY COMPONENTS
Via **Terraform** the infrastructure is created for this project on Azure:
* an Azure SQL Database and Azure Key Vault
* a Container App (application hosting)

Using the Python file `kaggle_data/upload_data_to_az_sql_db.py` the two relational datasets (Kaggle Electricity Prices and Consumer Price Index; both in CSV format) were uploaded to the **Azure SQL Database** with access managed by **Azure Key Vault**.

The Python file `main_kaggle_streamlit_app.py` handles the Dashboard UI via Streamlit library.

A `styling` module manages the user interface, including dynamic CSS injection for Light and Dark mode persistence.

A `kaggle.Dockerfile` file is used to create an **Image** for the **Container App** on Azure.

Under .github/workflows/ a `kaggle_deploy.yml` file is created to enable the **deployment of the application** on Azure (CI/CD).

The full project structure is shown in the diagram below.
```text
kaggle/
├── kaggle_data/                   # Core Data Logic Package
│   ├── __init__.py                # Makes folder a Python package
│   ├── config_loader.py           # Logic to parse the config.yaml file
│   ├── connect_to_az_sql_db.py    # Secure SQLAlchemy/PyODBC connection logic
│   ├── electricity_price_analyzer.py # Analysis, calculation and vizualisation functions
│   ├── kaggle_data_constants.py   # Global constants of dataset
│   ├── logger_setup.py            # Centralized logging configuration
│   ├── processor.py               # Relative paths for storage and PDF graph generation
│   └── upload_data_to_az_sql_db.py # Script for initial data ingestion to Azure
├── output/                        # Storage for exported PDF graphs
├── input_data/                    # Source CSV files
├── infrastructure/                # Terraform files (IaC) for Azure deployment
├── SQL_templates/                 # SQL scripts and View definitions
├── styling/                       # UI design and theme management
│   ├── theme_manager.py           # Logic for Light/Dark mode switching
│   └── style_kaggle_webapp.css    # Main stylesheet for the UI dashboard
├── config.yaml                    # Application paths
├── kaggle_application.log         # logs for the Kaggle pipeline
├── main_kaggle_streamlit_app.py   # Main Streamlit UI entry point
├── README.md                      # Detailed Kaggle project documentation
└── requirements.txt               # Project dependencies
```


## 3. USAGE EXAMPLE
This is a printscreen of the User Interface (UI) of the web application

![kaggle/UI_printscreens/UI_webapp_entry.png](UI_printscreens/UI_webapp_entry.png?raw=true)

The user can choose between three different types of analysis: 

![kaggle/UI_printscreens/UI_webapp_analysis_choice.png](UI_printscreens/UI_webapp_analysis_choice.png?raw=true)

This is an example output of the **interannual trend** for the State of Louisiana.

The graph shows a steep increase in the average electricity price for the transportation sector in 2005. A possible explanation for this observation is the impact of hurricane Katrina which hit large parts of the State of Louisiana in August 2005. 

![kaggle/example_output/interannual_trend_louisiana.png](example_output/interannual_trend_louisiana.png?raw=true)

An example output of the **interseasonal trend** for the residential sector in the State of New Mexico is shown below.

The heatmap clearly shows that since 2008, average electricity prices in New Mexico have a seasonal pattern, with higher prices during the summer months and lower prices in winter. A possible explanation for this observation is the higher temperatures during summer, which lead to increased use of air conditioning.

![kaggle/example_output/interseasonal_trend_new_mexico.png](example_output/interseasonal_trend_new_mexico.png?raw=true)

Below is an example of the **state ranking** analysis for the commercial sector, comparing 2008 against the 2023 base year.

The barchart illustrates that for approximately 66% of states, the average real electricity price decreased. Conversely, the remaining 33% exhibited an opposite trend, showing an increase in average real electricity prices.


<p align="center">
  <img src="example_output/state_ranking_2008_vs_2023.png?raw=true" width="700" />
</p>


### Watch Demo Video

<p align="center">
  <a href="https://drive.google.com/file/d/10EB1zN8bEev-8l-dgn_mpWqz5FozOfOv/view?usp=sharing">
    <img src="thumbnail/play_button.png" alt="Watch Demo Video" width="100">
  </a>
</p>



## 4. HOW IT WORKS
- **User Interface:** The front-end is built by the `streamlit` package integrated with a custom CSS styling module to provide a responsive look and feel with a Light/Dark mode option.
- **Fetching:** When the user enters a valid value in the input fields and presses the Generate Graph button, the Python file `connect_to_az_sql_db.py` is activated and connects with the Azure SQL database to retrieve the data.
- **Processing:** The Python file `electricity_price_analyzer.py` performs calculations and creates the requested visualization. The result is passed to the Python file `processor.py` which assigns a PDF extension to the graph. Finally, the result is passed to the Python file `main_kaggle_streamlit_app.py` which makes the graph available for the user.
- **Download:** A preview of the resulting graph is shown to the user in the web browser. The download button enables the user to download the graph in PDF format. 
- **Restart:** The restart button resets all fields back to the default state.


## 5. LICENSE
Distributed under the MIT License.


## 6. CONTACT
Created by Jeroen Schotmans

GitHub: https://github.com/jschotmans/portfolio
