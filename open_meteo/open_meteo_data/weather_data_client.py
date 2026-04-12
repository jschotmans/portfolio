#!/usr/bin/env

#Import of libraries and modules
import requests
import pandas as pd
import matplotlib
matplotlib.use('Agg') # To set the backend
import matplotlib.pyplot as plt
import io
import logging
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from fpdf import FPDF
from fpdf.fonts import FontFace
from fpdf.enums import XPos, YPos
from open_meteo_data import weather_utils
from open_meteo_data.format_coordinates import coordinate_formatter

# Get the logger configuration from main.py
logger = logging.getLogger(__name__)


#-------------------------------
# define class WeatherDataClient
#-------------------------------

class WeatherDataClient():

  BASE_URL = 'https://api.open-meteo.com/v1/forecast'

  def __init__(self, timeout = (3, 20)):
    self.timeout = timeout
    self._session = self.__path_session()
    self.weather_data = None 
    self.city_name = ''
    self.latitude = 0
    self.longitude = 0

  def __path_session(self):
    #---------------------------------------
    # 1. create private session path for API
    #---------------------------------------

    retry_strategy = Retry(total = 3, status_forcelist = [400, 404, 405, 429, 500, 502, 504])
    open_meteo_adapter = HTTPAdapter(max_retries=retry_strategy)
    self.BASE_URL #to request forecast data of the future 7 days

    session = requests.Session()
    session.mount("https://", open_meteo_adapter) #safety measure: if you go to a secure website, perform the retry_strategy

    return session

  def data_retrieval(self, 
                     city_name: str, 
                     latitude: float, 
                     longitude: float):
    #---------------------------------------------------------------------
    # 2. retieve the daily weather forecast data (7 days) for a location
    #---------------------------------------------------------------------
      self.city_name = city_name
      self.latitude = latitude
      self.longitude = longitude

      params = {
            "latitude": self.latitude,    # city coordinates
            "longitude": self.longitude,
            "daily": ["temperature_2m_max",
                      "temperature_2m_min",
                      "apparent_temperature_max",
                      "apparent_temperature_min",
                      "precipitation_sum",
                      "precipitation_hours",
                      "weather_code",
                      "sunrise",
                      "sunset",
                      "sunshine_duration",
                      "daylight_duration",
                      "wind_speed_10m_max",
                      "wind_direction_10m_dominant"], #daily forecast params

            "hourly": ["temperature_2m",
                       "apparent_temperature",
                       "cloud_cover",
                       "precipitation",
                       ], #hourly forecast params

            "forecast_days": 7, #forecast for 7 days
            "timezone": "auto",
            "models": "icon_seamless" #icon_seamless is used
        }

      self.weather_data = self.__make_request(params)  # Save the returned JSON into self.weather_data (see __make_request method())
      return self # Returning self allows for chaining: client.data_retrieval(...).generate_weekly_forecast_report_pdf()

  def __make_request(self, 
                     params: dict):
    #-------------------------------------------------------------------
    # 3. Private helper method to handle the request and error catching
    #-------------------------------------------------------------------
    try:
        #performing an API request with a timeout parameter
        response = self._session.get(self.BASE_URL, params=params, timeout=self.timeout)
        response.raise_for_status() #if the request is unsuccesfull, raise an exception

        #returning the data into dictionary format
        return response.json()

    except requests.exceptions.Timeout as err:
      raise Exception(f"The API request timed out: {err}") #raise exception if the code reaches this except branch

    except requests.exceptions.RequestException as err:
      raise Exception(f"An unexpected error occured: {err}.") #raise exception if the code reaches this except branch

    except Exception as err:
    # .error() signals something went wrong
    # exc_info=True adds the full technical error trace to the file automatically
      logger.error(f"An unexpected error occured. The API connection could not be established for {self.city_name}: {err}", exc_info=True)



  def generate_weekly_forecast_report_pdf(self):
    #------------------------
    # processing weekly data 
    #------------------------
    try:
        logger.info(f"Processing weekly forecast report for {self.city_name}...")


        dataframe_forecast_daily = pd.DataFrame(self.weather_data['daily'])

        #convert the day parameter (which is of type string) to a date object
        dataframe_forecast_daily['time']= pd.to_datetime(dataframe_forecast_daily['time'])

        #then convert the values to datetime object
        dataframe_forecast_daily['time'] = dataframe_forecast_daily['time'].dt.strftime('%a\n%d-%m-%Y')

        #Convert variables to integer values
        dataframe_forecast_daily['precipitation_hours'] = dataframe_forecast_daily['precipitation_hours'].astype(int)
        dataframe_forecast_daily['wind_speed_10m_max'] = dataframe_forecast_daily['wind_speed_10m_max'].astype(int)

        #Convert sunrise to datetime object --> display only the time (HH:MM)
        dataframe_forecast_daily['sunrise']= pd.to_datetime(dataframe_forecast_daily['sunrise'])
        dataframe_forecast_daily['sunrise'] = dataframe_forecast_daily['sunrise'].dt.strftime('%H:%M')

        #Convert sunset to datetime object --> display only the time (HH:MM)
        dataframe_forecast_daily['sunset']= pd.to_datetime(dataframe_forecast_daily['sunset'])
        dataframe_forecast_daily['sunset'] = dataframe_forecast_daily['sunset'].dt.strftime('%H:%M')

        #Convert sunshine duration in seconds to a readable format (HH:MM) using pd.to_timedelta module
        dataframe_forecast_daily['sunshine_duration']= pd.to_timedelta(dataframe_forecast_daily['sunshine_duration'], unit='s')
        dataframe_forecast_daily['sunshine_duration']=(
            (dataframe_forecast_daily['sunshine_duration'].dt.components.hours).astype(str).str.zfill(2) +
            "h : " + (dataframe_forecast_daily['sunshine_duration'].dt.components.minutes.astype(str).str.zfill(2)+ "min")
        )

            #Convert daylight duration in seconds to a readable format (HH:MM) using pd.to_timedelta module
        dataframe_forecast_daily['daylight_duration']= pd.to_timedelta(dataframe_forecast_daily['daylight_duration'], unit='s')
        dataframe_forecast_daily['daylight_duration']= ((dataframe_forecast_daily['daylight_duration'].dt.components.hours).astype(str).str.zfill(2)
            + "h : " + (dataframe_forecast_daily['daylight_duration'].dt.components.minutes.astype(str).str.zfill(2)+ "min")
        )


        dataframe_forecast_daily['wind_direction_10m_dominant'] = dataframe_forecast_daily['wind_direction_10m_dominant'].apply(weather_utils.get_wind_direction_text)

        #mapping WHO weather codes from pd.DataFrame to weather_codes dictionary and return the value of the dictionary
        dataframe_forecast_daily['weather_code'] = dataframe_forecast_daily['weather_code'].astype(int)
        dataframe_forecast_daily['weather_code'] = dataframe_forecast_daily['weather_code'].map(weather_utils.weather_codes)


        #rename the pandas columns names for reability purposes
        dataframe_forecast_daily = dataframe_forecast_daily.rename(columns= {'time': 'Day',
                                                                                'temperature_2m_max': 'Max temperature (°C)',
                                                                                'temperature_2m_min': 'Min temperature (°C)',
                                                                                'apparent_temperature_max': 'Max apparent temperature (°C)',
                                                                                'apparent_temperature_min': 'Min apparent temperature (°C)',
                                                                                'precipitation_sum': 'Total precipitation/day (mm)',
                                                                                'precipitation_hours': 'Total hours of precipitation (h)',
                                                                                'weather_code': 'Weather code (WMO)',
                                                                                'sunrise': 'Sunrise',
                                                                                'sunset': 'Sunset',
                                                                                'sunshine_duration': 'Sunshine duration',
                                                                                'daylight_duration': 'Daylight duration',
                                                                                'wind_speed_10m_max': 'Max wind speed (km/h)',
                                                                                'wind_direction_10m_dominant': 'Wind direction'})


        dataframe_forecast_daily.set_index('Day', inplace=True) #set Day parameter as index
        final_daily_table = dataframe_forecast_daily.T #transpose the dataframe (columns become rows and vice versa)


        daily_params_to_print = [
            'Max temperature (°C)',
            'Min temperature (°C)',
            'Total precipitation/day (mm)',
            'Total hours of precipitation (h)',
            'Weather code (WMO)',
            'Max wind speed (km/h)',
            'Wind direction',
            'Sunrise',
            'Sunset',
            'Sunshine duration',
            'Daylight duration'
            ] #select column names to be printed in pdf table
        
        return self.__create_weekly_forecast_report_pdf(final_daily_table.loc[daily_params_to_print])
    
    except Exception as e:
        logger.info(f"An error occured while executing function 'generate_weekly_forecast_report_pdf' for  {self.city_name}: {e}.")


  def __create_weekly_forecast_report_pdf(self, 
                                       df_daily: pd.DataFrame):
        #----------------------------------
        # create table and graphs output
        #----------------------------------
        try:

            pdf = FPDF(orientation='L')
            pdf.add_page()
            pdf.set_font("helvetica", size=10)


            # 1. ----The Title of the table----

            pdf.set_font("helvetica", style="B", size=16)
            # 0 betekent de volledige breedte van de pagina
            title = f"7 Day Weather Forecast for {self.city_name} | {coordinate_formatter(self.latitude, 'N', 'S')}, {coordinate_formatter(self.longitude, 'E', 'W')}"

            # 0, 7: 0 means full width of page, 7 sets the distance to the table
            pdf.cell(0, 7, title, align="LEFT",
                        new_x=XPos.LMARGIN, new_y=YPos.NEXT)

            # Add some white space after the title
            pdf.set_y(pdf.get_y() + 3)

            # Reset font naar to regular font (="")
            pdf.set_font("helvetica", style="", size=10)


            # 2. ----The Table itself----

            # Define styles
            header_style = FontFace(
                fill_color=(0, 100, 0),    # Darkgreen
                color=(255, 255, 255),     # White
                emphasis="BOLD"            
            )

            first_col_style = FontFace(
                fill_color=(240, 240, 240), # Lightgray
                emphasis="BOLD"             
            )


            # Create a table structure of the pd.DataFrame
            with pdf.table(headings_style = header_style, col_widths=(45, 40, 40, 40, 40, 40, 40, 40, 40), text_align="CENTER") as table:
                # Add headers (=days of week and dates)
                header = table.row()
                header.cell("Parameter") # set word 'parameter' in header_style


                for col in df_daily.columns: 
                    header.cell(col) # gets dates in header_style

                # Add rows (parameters)
                for i in range(len(df_daily)):
                    row = table.row()

                    row.cell(df_daily.index[i], style=first_col_style, align="LEFT") # name of parameter

                    for val in df_daily.iloc[i]:
                        row.cell(str(val)) # value for parameters (standard white color)



            # --- 3. Add the source at bottom of the table ---

            # add some white space after the table
            pdf.set_y(pdf.get_y() + 3)

            # set font smaller and in italic font
            pdf.set_font("helvetica", style="I", size=8)

            source_text = "source: https://open-meteo.com/en/docs/dwd-api ----- weather model: DWD/icon_seamless"

            pdf.multi_cell(0, 5, source_text, align="LEFT",
                            new_x=XPos.LMARGIN, new_y=YPos.NEXT)


            return pdf
        
        except Exception as e:
            logger.info(f"An error occured while executing function '__create_weekly_forecast_report_pdf' for  {self.city_name}: {e}.")


  def generate_hourly_forecast_report_pdf(self, 
                                          ndays=7):
    #------------------------
    # processing hourly data 
    #------------------------

    try:

        logger.info(f"Processing hourly forecast report ({ndays} days) for {self.city_name}...")


        dataframe_forecast_hourly = pd.DataFrame(self.weather_data['hourly'])

        #Filter each 24h hours per day (ndays) from hourly dataframe
        df_forecast_ndays = dataframe_forecast_hourly.head(ndays*24).copy()


        # Generate n graphs (1 per day)
        graphs_ndays = []

        #Calculate time parameter
        dataframe_forecast_daily = pd.DataFrame(self.weather_data['daily'])
        dataframe_forecast_daily['time']= pd.to_datetime(dataframe_forecast_daily['time'])
        dataframe_forecast_daily['time'] = dataframe_forecast_daily['time'].dt.strftime('%A, %d %B %Y')
        dates = [d for d in dataframe_forecast_daily['time']]


        for i in range(ndays):
            # Select 24h per day (ndays = total number of days)
            day_data = df_forecast_ndays.iloc[i*24 : (i+1)*24]
            hours = list(range(24))

            fig, ax1 = plt.subplots(figsize=(11.0, 4.5))

            # Axis 1: Temperature and Apparent temperature
            ax1.plot(hours, day_data['temperature_2m'], marker = 'o', color='red', label='Temperature', linewidth=2, markersize=4)
            ax1.plot(hours, day_data['apparent_temperature'], marker = 'o', color='orange', label='Apparent Temperature', linestyle='--', markersize=4)
            ax1.set_ylabel('Temperature (°C)', color='black', fontweight='regular')
            ax1.set_xlabel('Hour of the day')
            ax1.set_xticks(hours)
            # Find the lowest value between temperature an apparent temperature columns
            y_min = min(day_data['temperature_2m'].min(), day_data['apparent_temperature'].min())
            # Find the highest value between temperature an apparent temperature columns
            y_max = max(day_data['temperature_2m'].max(), day_data['apparent_temperature'].max())
            # Set limits with a small padding (3 degrees)
            ax1.set_ylim(y_min - 3, y_max + 3)



            # Axis 2: Cloud cover
            ax2 = ax1.twinx()
            ax2.fill_between(hours, day_data['cloud_cover'], color='gray', alpha=0.1)
            ax2.set_ylabel('Cloud cover (%)', color='black', fontweight='regular')
            ax2.set_ylim(0, 105)

            # Axis 3: Precipitation
            ax3 = ax1.twinx()

            # keep the offset so the precipitation bars will not cross the temperature axis text
            ax3.spines['right'].set_position(('outward', 50))

            # display precipitation as bars
            ax3.bar(hours, day_data['precipitation'], color='dodgerblue', alpha=0.7)
            ax3.set_ylabel('Total Precipitation (mm)', color='black', fontweight='regular')

            # dynamic scale for precipitation: minimum 0 to 2mm (in case of no precipitation), higher if precipitation increases
            max_precipitation = day_data['precipitation'].max()
            ax3.set_ylim(0, max(max_precipitation + 1, 2))

            # set title
            ax1.set_title(f"Hourly Weather Forecast for {self.city_name} | {coordinate_formatter(self.latitude, 'N', 'S')}, {coordinate_formatter(self.longitude, 'E', 'W')} \n {dates[i]}",
                    fontsize=16,
                    fontweight='bold',
                    pad=16,
                    color='black',
                    loc='center')

            # set legend
            fig.legend(['Temperature', 'Feels like temperature', 'Cloud cover', 'Total Precipitation'],
                    loc='upper center',
                    bbox_to_anchor=(0.5, 0.1),
                    ncol=6,
                    fontsize=10)

            # add gridlines on both axes
            ax1.grid(visible=True, which='major', axis='both', linestyle='-', alpha=0.2)

            # create space at the header for title
            plt.tight_layout(rect=[0, 0.1, 1, 0.95])

            # Buffer storage
            img_buf = io.BytesIO()
            plt.savefig(img_buf, format='png', bbox_inches='tight', dpi=150)
            plt.close(fig) # Close the graph to save memory
            img_buf.seek(0)
            graphs_ndays.append(img_buf)
        

        #Create hourly weather forecast graphs

        pdf = FPDF(orientation='L')
        pdf.add_page()
        pdf.set_font("helvetica", size=10)

        for img in graphs_ndays:
            pdf.image(img, x=10, w=280)
            pdf.ln(1)

            # --- Add the source text at bottom of the graph ---

            # add some white space after the graph
            pdf.set_y(pdf.get_y() + 3)

            # set font smaller and in italic font
            pdf.set_font("helvetica", style="I", size=8)

            source_text = "source: https://open-meteo.com/en/docs/dwd-api ----- weather model: DWD/icon_seamless"

            pdf.multi_cell(0, 5, source_text, align="LEFT",
                            new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        
        return pdf
    
    except Exception as e:
        logger.exception(f"An error occured while executing function 'generate_hourly_forecast_report_pdf' for  {self.city_name}: {e}.")
        return None
       


  def generate_full_forecast_report_pdf(self):
    #---------------------------------------------
    # processing weeky and hourly data for 7 days 
    #---------------------------------------------
    try:
        logger.info(f"Processing full weather report (weekly and hourly) for {self.city_name}...")
        logger.info("".center(80, '-'))

    #-------------------------------------------
    # part 1: processing weekly data for 7 days
    #--------------------------------------------

        dataframe_forecast_daily = pd.DataFrame(self.weather_data['daily'])

        #convert the day parameter (which is of type string) to a date object
        dataframe_forecast_daily['time']= pd.to_datetime(dataframe_forecast_daily['time'])

        #then convert the values to datetime object
        dataframe_forecast_daily['time'] = dataframe_forecast_daily['time'].dt.strftime('%a\n%d-%m-%Y')

        #Convert variables to integer values
        dataframe_forecast_daily['precipitation_hours'] = dataframe_forecast_daily['precipitation_hours'].astype(int)
        dataframe_forecast_daily['wind_speed_10m_max'] = dataframe_forecast_daily['wind_speed_10m_max'].astype(int)

        #Convert sunrise to datetime object --> display only the time (HH:MM)
        dataframe_forecast_daily['sunrise']= pd.to_datetime(dataframe_forecast_daily['sunrise'])
        dataframe_forecast_daily['sunrise'] = dataframe_forecast_daily['sunrise'].dt.strftime('%H:%M')

        #Convert sunset to datetime object --> display only the time (HH:MM)
        dataframe_forecast_daily['sunset']= pd.to_datetime(dataframe_forecast_daily['sunset'])
        dataframe_forecast_daily['sunset'] = dataframe_forecast_daily['sunset'].dt.strftime('%H:%M')

        #Convert sunshine duration in seconds to a readable format (HH:MM) using pd.to_timedelta module
        dataframe_forecast_daily['sunshine_duration']= pd.to_timedelta(dataframe_forecast_daily['sunshine_duration'], unit='s')
        dataframe_forecast_daily['sunshine_duration']=(
            (dataframe_forecast_daily['sunshine_duration'].dt.components.hours).astype(str).str.zfill(2) +
            "h : " + (dataframe_forecast_daily['sunshine_duration'].dt.components.minutes.astype(str).str.zfill(2)+ "min")
        )

            #Convert daylight duration in seconds to a readable format (HH:MM) using pd.to_timedelta module
        dataframe_forecast_daily['daylight_duration']= pd.to_timedelta(dataframe_forecast_daily['daylight_duration'], unit='s')
        dataframe_forecast_daily['daylight_duration']= ((dataframe_forecast_daily['daylight_duration'].dt.components.hours).astype(str).str.zfill(2)
            + "h : " + (dataframe_forecast_daily['daylight_duration'].dt.components.minutes.astype(str).str.zfill(2)+ "min")
        )


        dataframe_forecast_daily['wind_direction_10m_dominant'] = dataframe_forecast_daily['wind_direction_10m_dominant'].apply(weather_utils.get_wind_direction_text)

        #mapping WHO weather codes from pd.DataFrame to weather_codes dictionary and return the value of the dictionary
        dataframe_forecast_daily['weather_code'] = dataframe_forecast_daily['weather_code'].astype(int)
        dataframe_forecast_daily['weather_code'] = dataframe_forecast_daily['weather_code'].map(weather_utils.weather_codes)


        #rename the pandas columns names for reability purposes
        dataframe_forecast_daily = dataframe_forecast_daily.rename(columns= {'time': 'Day',
                                                                                'temperature_2m_max': 'Max temperature (°C)',
                                                                                'temperature_2m_min': 'Min temperature (°C)',
                                                                                'apparent_temperature_max': 'Max apparent temperature (°C)',
                                                                                'apparent_temperature_min': 'Min apparent temperature (°C)',
                                                                                'precipitation_sum': 'Total precipitation/day (mm)',
                                                                                'precipitation_hours': 'Total hours of precipitation (h)',
                                                                                'weather_code': 'Weather code (WMO)',
                                                                                'sunrise': 'Sunrise',
                                                                                'sunset': 'Sunset',
                                                                                'sunshine_duration': 'Sunshine duration',
                                                                                'daylight_duration': 'Daylight duration',
                                                                                'wind_speed_10m_max': 'Max wind speed (km/h)',
                                                                                'wind_direction_10m_dominant': 'Wind direction'})


        dataframe_forecast_daily.set_index('Day', inplace=True) #set Day parameter as index
        final_daily_table = dataframe_forecast_daily.T #transpose the dataframe (columns become rows and vice versa)


        daily_params_to_print = [
            'Max temperature (°C)',
            'Min temperature (°C)',
            'Total precipitation/day (mm)',
            'Total hours of precipitation (h)',
            'Weather code (WMO)',
            'Max wind speed (km/h)',
            'Wind direction',
            'Sunrise',
            'Sunset',
            'Sunshine duration',
            'Daylight duration'
            ] #select column names to be printed in pdf table


    #-------------------------------------------
    # part 2: processing hourly data for 7 days
    #--------------------------------------------

        dataframe_forecast_hourly = pd.DataFrame(self.weather_data['hourly'])

        #Filter each 24h hours for 7 days from hourly dataframe
        df_forecast_7days = dataframe_forecast_hourly.head(7*24).copy()


        # Generate 7 graphs (1 per day)
        graphs_7days = []

        #Calculate time parameter
        dataframe_forecast_daily = pd.DataFrame(self.weather_data['daily'])
        dataframe_forecast_daily['time']= pd.to_datetime(dataframe_forecast_daily['time'])
        dataframe_forecast_daily['time'] = dataframe_forecast_daily['time'].dt.strftime('%a, %d %B %Y')
        dates = [d for d in dataframe_forecast_daily['time']]

        for i in range(7):
            # Select 24h per day (7 days in total)
            day_data = df_forecast_7days.iloc[i*24 : (i+1)*24]
            hours = list(range(24))

            fig, ax1 = plt.subplots(figsize=(11.0, 4.5))

            # Axis 1: Temperature and Apparent temperature
            ax1.plot(hours, day_data['temperature_2m'], marker = 'o', color='red', label='Temperature', linewidth=2, markersize=4)
            ax1.plot(hours, day_data['apparent_temperature'], marker = 'o', color='orange', label='Apparent Temperature', linestyle='--', markersize=4)
            ax1.set_ylabel('Temperature (°C)', color='black', fontweight='regular')
            ax1.set_xlabel('Hour of the day')
            ax1.set_xticks(hours)
            # Find the lowest value between temperature an apparent temperature columns
            y_min = min(day_data['temperature_2m'].min(), day_data['apparent_temperature'].min())
            # Find the highest value between temperature an apparent temperature columns
            y_max = max(day_data['temperature_2m'].max(), day_data['apparent_temperature'].max())
            # Set limits with a small padding (3 degrees)
            ax1.set_ylim(y_min - 3, y_max + 3)

            # Axis 2: Cloud cover
            ax2 = ax1.twinx()
            ax2.fill_between(hours, day_data['cloud_cover'], color='gray', alpha=0.1)
            ax2.set_ylabel('Cloud cover (%)', color='black', fontweight='regular')
            ax2.set_ylim(0, 105)

            # Axis 3: Precipitation
            ax3 = ax1.twinx()

            # keep the offset so the precipitation bars will not cross the temperature axis text
            ax3.spines['right'].set_position(('outward', 50))

            # display precipitation as bars
            ax3.bar(hours, day_data['precipitation'], color='dodgerblue', alpha=0.7)
            ax3.set_ylabel('Total Precipitation (mm)', color='black', fontweight='regular')

            # dynamic scale for precipitation: minimum 0 to 2mm (in case of no precipitation), higher if precipitation increases
            max_precipitation = day_data['precipitation'].max()
            ax3.set_ylim(0, max(max_precipitation + 1, 2))

            # set title
            ax1.set_title(f"Hourly Weather Forecast for {self.city_name} | {coordinate_formatter(self.latitude, 'N', 'S')}, {coordinate_formatter(self.longitude, 'E', 'W')} \n {dates[i]}",
                    fontsize=16,
                    fontweight='bold',
                    pad=16,
                    color='black',
                    loc='center')

            # set legend
            fig.legend(['Temperature', 'Feels like temperature', 'Cloud cover', 'Total Precipitation'],
                    loc='upper center',
                    bbox_to_anchor=(0.5, 0.1),
                    ncol=6,
                    fontsize=10)

            # add gridlines on both axes
            ax1.grid(visible=True, which='major', axis='both', linestyle='-', alpha=0.2)

            # create space at the header for title
            plt.tight_layout(rect=[0, 0.1, 1, 0.95])

            # Buffer storage
            img_buf = io.BytesIO()
            plt.savefig(img_buf, format='png', bbox_inches='tight', dpi=150)
            plt.close(fig) # Close the graph to save memory
            img_buf.seek(0)
            graphs_7days.append(img_buf)



        #Call private method self.__create_table_and_graph_report_pdf() with dataframe and graphs
        return self.__create_full_forecast_report_pdf(final_daily_table.loc[daily_params_to_print], graphs_7days)

    except Exception as e:
        logger.exception(f"An error occured while executing function 'generate_full_forecast_report_pdf' for  {self.city_name}: {e}.")

  def __create_full_forecast_report_pdf(self, 
                                          df_daily: pd.DataFrame, 
                                          graphs: list):
    #----------------------------------
    # create table and graphs output
    #----------------------------------

    try:
        pdf = FPDF(orientation='L')
        pdf.add_page()
        pdf.set_font("helvetica", size=10)


        # 1. ----The Title of the table----

        pdf.set_font("helvetica", style="B", size=16)

        title = f"7 Day Weather Forecast for {self.city_name} | {coordinate_formatter(self.latitude, 'N', 'S')}, {coordinate_formatter(self.longitude, 'E', 'W')}"

        # 0, 7: 0 means full width of page, 7 sets the distance to the table
        pdf.cell(0, 7, title, align="LEFT",
                new_x=XPos.LMARGIN, new_y=YPos.NEXT)

        # Add some white space after the title
        pdf.set_y(pdf.get_y() + 3)

        # Reset font naar to regular font (="")
        pdf.set_font("helvetica", style="", size=10)



        # 2. ----The Table itself----

        # Define styles
        header_style = FontFace(
            fill_color=(0, 100, 0),    # Darkgreen
            color=(255, 255, 255),     # White
            emphasis="BOLD"            
        )

        first_col_style = FontFace(
            fill_color=(240, 240, 240), # Lightgray
            emphasis="BOLD"             
        )


        # Create a table structure of the pd.DataFrame
        with pdf.table(headings_style = header_style, col_widths=(45, 40, 40, 40, 40, 40, 40, 40, 40), text_align="CENTER") as table:
            # Add headers (=days of week and dates)
            header = table.row()
            header.cell("Parameter") # set word 'parameter' in header_style


            for col in df_daily.columns: 
                header.cell(col) # gets dates in header_style

            # Add rows (parameters)
            for i in range(len(df_daily)):
                row = table.row()

                row.cell(df_daily.index[i], style=first_col_style, align="LEFT") # name of parameter

                for val in df_daily.iloc[i]:
                    row.cell(str(val)) # value for parameters (standard white color)



        # --- 3. Add source at bottom of the table ---

        # add some white space after the table
        pdf.set_y(pdf.get_y() + 3)

        # set font smaller and in italic font
        pdf.set_font("helvetica", style="I", size=8)

        source_text = "source: https://open-meteo.com/en/docs/dwd-api ----- weather model: DWD/icon_seamless"

        pdf.multi_cell(0, 5, source_text, align="LEFT",
                    new_x=XPos.LMARGIN, new_y=YPos.NEXT)


        # reset font naar to regular font (="")
        pdf.set_font("helvetica", style="", size=16)


        #  ---4. Add graphs from list ---
        for img in graphs:
            pdf.image(img, x=10, w=280)
            pdf.ln(1)

            #Add the source text at bottom of the graph

            # add some white space after the graph
            pdf.set_y(pdf.get_y() + 3)

            # set font smaller and in italic font
            pdf.set_font("helvetica", style="I", size=8)

            source_text = "source: https://open-meteo.com/en/docs/dwd-api ----- weather model: DWD/icon_seamless"

            pdf.multi_cell(0, 5, source_text, align="LEFT",
                            new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        

        return pdf
    
    except Exception as e:
        logger.info(f"An error occured while executing function '__create_full_forecast_report_pdf' for  {self.city_name}: {e}.")




if __name__ == '__main__':
  client = WeatherDataClient()

