# Meteo Data Pipeline - Automated Weather Forecast Reporting Tool

## 1. DESCRIPTION

This cloud-based web application allows a user to download three different types of 
weather forecast reports. The program fetches meteorological data from Open-Meteo API,
using the German DWD ICON model.

The application specifically fetches:
* Daily forecast parameters: min/max temperature (2m), precipitation sum, precipitation hours, weather code, sunrise, sunset, sunshine duration, daylight duration, max wind speed (10m) and dominant wind direction (10m).

* Hourly forecast parameters: temperature (2m), apparent temperature, cloud cover and precipitation.

It processes these parameters into 3 different weather forecast reports in PDF format:
1. A daily report: a standard 7-day forecast (present day plus six following days)
2. An hourly report: selection between 1 and 7 days with hourly forecast (1 = present day, 7 = present day plus six following days)
3. A combined report (daily + hourly): a standard 7-day forecast (present day plus six following days)


## 2. SETUP & CREDENTIALS
Since this web application uses a free tier of the Open-Meteo API, there is no API key required to authenticate.
The daily limit is set to 10.000 calls/day. This tool cannot be used for commercial purpose.

An app.Dockerfile is created to setup the Container App on Azure.

Under .github/workflows/ a deploy.yml is created to enable the deployment of the application on Azure.

The project structure is shown in the diagram below.

![open-meteo/diagram_project_structure/open_meteo_project.png](diagram_project_structure/open_meteo_project.png?raw=true)


## 3. USAGE EXAMPLE
This is a printscreen of the GUI of the web application 

![open-meteo/example_output/printscreen_gui_webapp.png](example_output/printscreen_gui_webapp.png?raw=true)

The user can select between 3 different weather forecast report types.

This is an example output of daily weather forecast report for Korenmarkt, Gent (Belgium) on 16 April 2026.

![open-meteo/example_output/20260416_daily_weather_report_Gent.png](example_output/20260416_daily_weather_report_Gent.png?raw=true)

This is an example output of an hourly weather forecast report (number of days = 1) for Via Celio Vibenna, Rome (Italy) on 16 April 2026.

![open-meteo/example_output/20260416_hourly_weather_report_Rome.png](example_output/20260416_hourly_weather_report_Rome.png?raw=true)

To start a new search, the user presses first the restart button to empty the input field.

## 4. HOW IT WORKS
- Graphical User Interface: the streamlit package is used to create the look and feel of the web application.
- Fetching: When the user enters a valid location and presses the button Generate Report in the web application, the geopy package calculates the coordinates (LAT LON format) for the given location.
- Processing: The class weather_data_client performs an Open-Meteo API request using the received coordinates and builds
the selected weather forecast report.
- Download: A message is shown to the user when the report is ready for download. If an error occurred, a notification is sent to the screen.


## 5. LICENSE
Distributed under the MIT License.


## 6. CONTACT
Created by Jeroen Schotmans

GitHub: https://github.com/jschotmans/portfolio