#!/usr/bin/env

# --- Imports ---
import streamlit as st
import os
from open_meteo_data.processor import (processor_weekly_table_report, 
                                       processor_hourly_graph_report, 
                                       processor_combined_report
                                       )
from open_meteo_data import geocoding

#---------------------------
# Define Callback functions
#---------------------------

# --- Define the Reset Function (The Callback) ---
def reset_app():
    # This runs BEFORE the script renders anything
    st.session_state.city_input = ""
    st.session_state.pdf_path = None
    st.session_state.pdf_bytes = None


# --- Initialize session state ---
if 'processing' not in st.session_state:
    st.session_state.processing = False

def start_processing():
    st.session_state.processing = True


#-----------------------------------------
# Setup and Configuration of Streamlit app
#-----------------------------------------


# --- 0. PAGE CONFIG ---
st.set_page_config(page_title="Meteo Data Pipeline", page_icon="🌤️")

# --- 1. INITIALIZE SESSION STATE ---
if "pdf_path" not in st.session_state:
    st.session_state.pdf_path = None

if "pdf_bytes" not in st.session_state: 
    st.session_state.pdf_bytes = None

# add a key for the city input
if "city_input" not in st.session_state:
    st.session_state.city_input = ""


st.title("Meteo Data Pipeline")
st.subheader("Automated Weather Forecast Reporting Tool")
st.markdown("---")
st.markdown("Enter details below to generate a PDF weather forecast report.")

# --- 2. User Inputs (Manual Entry) ---
st.header("1. Location")
city = st.text_input(
    label="Point of interest", 
    placeholder="e.g. Grote Markt 1, Antwerpen",
    help="Enter the name of a city or point of interest for which you like to receive a weather forecast report.",
    key = "city_input"
 )


# --- 3. Report Type Selection ---
st.header("2. Report Options")
report_type = st.selectbox(
    "Select Report Type",
    ["Daily", "Hourly", "Combined (Daily + Hourly)"]
)

# --- 4. Logic for Disabling UI ---
# Calculate this upfront so it can be used for both the hourly slider and the generate button
is_disabled = st.session_state.processing or not city


# --- 5. Dynamic Slider ---
# Only show the slider if the user picks Hourly graphs
ndays = 7
if report_type == "Hourly":
    # Pass the disabled parameter here
    ndays = st.slider("Select number of days for hourly data", 
                      1, 7, 3,
                      disabled=is_disabled)
elif report_type == "Daily":
    st.info("The daily report is a standard 7-day forecast.")
elif report_type == "Combined (Daily + Hourly)":
    st.info("The combined report is a standard 7-day forecast.")


# --- Test API connectivity ---
try:
    import requests
    response = requests.get("https://api.open-meteo.com/v1/forecast?latitude=0&longitude=0", timeout=5)
    st.write(f"✅ API reachable: {response.status_code}")
except Exception as e:
    st.write(f"❌ API unreachable: {e}")

# --- 6. Execution ---
# The generate button and hourly slider are disabled if:
# 1. The script is currently processing OR
# 2. The city input is empty
button_disabled = st.session_state.processing or not city

if st.button("Generate Report", on_click=start_processing, disabled=button_disabled):
        # Reset previous path so old reports don't show up if this one fails
        st.session_state.pdf_path = None 
        st.session_state.pdf_bytes = None 

        try:
            with st.spinner("Finding location and generating PDF report. This might take 20 seconds..."):
                # Get coordinates ONLY when button is clicked
                coordinates = geocoding.get_coordinates(city)

                if coordinates is not None:
                    lat, lon = [round(x, 2) for x in coordinates] #unpack coordinates tuple into lat, lon variables and round them to 2 decimals
                    
                
                    # Route to the correct function based on selection
                    if report_type == "Daily":
                        st.session_state.pdf_path = processor_weekly_table_report(city, lat, lon)
                        
                    elif report_type == "Hourly":
                        st.session_state.pdf_path = processor_hourly_graph_report(city, lat, lon, ndays)
                        
                    else: # Combined report (Daily + Hourly)
                        st.session_state.pdf_path = processor_combined_report(city, lat, lon)

                    # Check if file was actually created
                    if st.session_state.pdf_path and os.path.exists(st.session_state.pdf_path):
                         # READ PDF INTO BYTES 
                        try:
                            with open(st.session_state.pdf_path, "rb") as f:
                                st.session_state.pdf_bytes = f.read()
                        except Exception as e:
                            st.error(f"Failed to read PDF file: {e}")
                            st.session_state.pdf_bytes = None
                    else:
                        st.error("Could not generate PDF report. Please contact your IT support (check logs for details.)")

               
                else:
                    st.error(f"Could not find coordinates for '{city}'.")
                    
        except Exception as e:
            st.error(f"An error occurred: {e}")
        
        finally:
            st.session_state.processing = False


# --- 7. Download & restart ---
# If a PDF path exists in our "memory" (session_state), show the download button
if st.session_state.pdf_bytes:  # Check bytes, not path/file
    st.divider() # Adds a visual line
    st.success("Your report is ready for download.")

    

    st.download_button(
        label="Download PDF Report",
        data=st.session_state.pdf_bytes,
        file_name=os.path.basename(st.session_state.pdf_path),
        mime="application/pdf"
        )
    
    # 
    # use on_click to trigger the callback function defined at the top
    st.button("Restart", on_click=reset_app)


st.markdown("---")
st.caption("Powered by [Open-Meteo API](https://open-meteo.com/) | Weather data provided under the [Non-Commercial License](https://open-meteo.com/en/terms)")