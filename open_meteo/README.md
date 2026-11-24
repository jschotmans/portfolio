# Meteo Data Pipeline - Automated Weather Forecast Reporting Tool

## 1. DESCRIPTION
This cloud-based web application allows a user to download three different types of 
weather forecast reports. The program fetches meteorological data from Open-Meteo API,
using the German DWD ICON model.

The application fetches **daily** and **hourly** forecast parameters, as shown in the class diagram below:

```mermaid
classDiagram
    direction LR
    class Daily Parameters {
        +ISO8601 time
        +float temperature_2m_max [°C]
        +float temperature_2m_min [°C]
        +float precipitation_sum [mm]
        +int precipitation_hours [h]
        +int weather_code [WMO]
        +ISO8601 sunrise
        +ISO8601 sunset
        +float sunshine_duration [s]
        +float daylight_duration [s]
        +float wind_speed_10m_max [km/h]
        +int wind_direction_10m_dominant [°]
    }

    class Hourly Parameters {
        +ISO8601 time
        +float temperature_2m [°C]
        +float apparent_temperature [°C]
        +int cloud_cover [%]
        +float precipitation [mm]
    }

    OpenMeteoAPI --|> Daily Parameters : fetches
    OpenMeteoAPI --|> Hourly Parameters : fetches
```

It processes these parameters into three different weather forecast reports in PDF format:
1. **A daily report:** a standard 7-day forecast (present day plus six following days)
2. **An hourly report:** selection between 1 and 7 days with hourly forecast (1 = present day, 7 = present day plus six following days)
3. **A combined report (daily + hourly):** a standard 7-day forecast (present day plus six following days)


## 2. INFRASTRUCTURE AND KEY COMPONENTS
Since this web application uses a free tier of the Open-Meteo API, there is no API key required to authenticate.
The daily limit is set to 10.000 calls/day. This tool cannot be used for commercial purpose.

Via **Terraform** the infrastructure is created for this project on Azure:
* a Container App (application hosting)

An `open_meteo.Dockerfile` file is used to create an **Image** for the **Container App** on Azure.

Under .github/workflows/ a `open_meteo_deploy.yml` is created to enable the **deployment of the application** on Azure (CI/CD).

The full project structure is shown in the diagram below.
```text
open_meteo/
├── .vscode/                        # Editor-specific settings
├── example_output/                 # Sample data previews
├── infrastructure/                 # Terraform files (IaC) for Azure deployment
├── open_meteo_data/                # Core Data Logic Package
│   ├── __init__.py                 # Makes the folder a Python package
│   ├── config_loader.py            # Logic to parse the config.yaml file
│   ├── format_coordinates.py       # Latitude/Longitude string formatting
│   ├── geocoding.py                # City-to-coordinate transformation logic
│   ├── logger_setup.py             # Centralized logging configuration
│   ├── processor.py                # Data transformation and PDF generation
│   ├── weather_data_client.py      # Open–Meteo API connection
│   └── weather_utils.py            # Meteorological helper functions
├── processed_output/               # Storage for generated PDF files
├── application.log                 # Runtime logs for troubleshooting
├── config.yaml                     # Application paths
├── main_open_meteo_streamlit_app.py # Main Streamlit UI entry point
├── README.md                       # Project overview and documentation
└── requirements.txt                # Project dependencies
```


## 3. USAGE EXAMPLE
This is a printscreen of the User Interface (UI) of the web application 

<p align="center">
  <img src="example_output/printscreen_ui_webapp.png?raw=true" width="700" alt="Web app UI screenshot" />
</p>

The user can choose between three different weather forecast report types.

This is an example output of **a daily weather forecast report** for Korenmarkt, Gent on 16 April 2026.

![open-meteo/example_output/20260416_daily_weather_report_Gent.png](example_output/20260416_daily_weather_report_Gent.png?raw=true)

This is an example output of **an hourly weather forecast report** (number of days = 1) for Via Celio Vibenna, Rome (Italy) on 16 April 2026.

![open-meteo/example_output/20260416_hourly_weather_report_Rome.png](example_output/20260416_hourly_weather_report_Rome.png?raw=true)

### Watch Demo Video

<p align="center">
  <a href="https://drive.google.com/file/d/1GQ8-0F1xv23_-dK5G0usUCjbWXCHG-z6/view?usp=sharing">
    <img src="thumbnail/play_button.png" alt="Watch Demo Video" width="100">
  </a>
</p>


## 4. HOW IT WORKS
- **User Interface:** The front-end is built by the `streamlit` package to provide a responsive look and feel.
- **Fetching:** When the user enters a valid location and presses the button Generate Report, the Python file `geocoding.py` calculates the coordinates (LAT LON format) for the given location.
- **Processing:** The Python file `weather_data_client.py` performs an Open-Meteo API request using the received coordinates and builds the requested weather forecast report. The result is passed to the Python file `processor.py` which assigns a PDF extension to the report. Finally, the result is passed to the Python file `main_open_meteo_streamlit_app.py` which makes the report available for the user.
- **Download:** A message is shown to the user when the report is ready for download. If an error occurred, a notification is sent to the screen.
- **Restart:** The restart button resets the input field back to the default state.

## 5. LICENSE
Distributed under the MIT License.


## 6. CONTACT
Created by Jeroen Schotmans

GitHub: https://github.com/jschotmans/portfolio