#!/usr/bin/env

# --- Imports ---
import streamlit as st
import os
from open_meteo_data.processor import (processor_weekly_table_report, 
                                       processor_hourly_graph_report, 
                                       processor_combined_report
                                       )
from open_meteo_data import geocoding


# --- 0. PAGE CONFIG ---
st.set_page_config(page_title="Weather Report Generator", page_icon="🌤️")

# --- 1. INITIALIZE SESSION STATE ---
if "pdf_path" not in st.session_state:
    st.session_state.pdf_path = None

# add a key for the city input
if "city_input" not in st.session_state:
    st.session_state.city_input = ""


st.title("Weather Report Generator")
st.markdown("Enter details below to generate a PDF weather forecast report.")

# --- 2. User Inputs (Manual Entry) ---
st.header("1. Location")
city = st.text_input(
    label="Point of interest", 
    placeholder="e.g. London, Eiffel Tower Paris, Nieuwstraat Brussel, ...",
    help="Enter the name of a city or point of interest for which you like to receive a weather forecast report.",
    key = "city_input"
 )


# --- 3. Report Type Selection ---
st.header("2. Report Options")
report_type = st.selectbox(
    "Select Report Type",
    ["7-Day Table (Daily)", "Hourly Graphs", "Combined (Table + Hourly Graphs)"]
)

# --- 4. Dynamic Slider ---
# Only show the slider if the user picks Graphs
ndays = 7
if report_type == "Hourly Graphs":
    ndays = st.slider("Number of days for hourly data", 1, 7, 3)
else:
    st.info("The Table report is a standard 7-day forecast.")

# --- 5. Execution ---
if st.button("Generating Report"):
    if not city:
        st.warning("Please enter a city name first.")

    else:
        # Reset previous path so old reports don't show up if this one fails
        st.session_state.pdf_path = None 

        try:
            with st.spinner("Finding location and generating PDF report..."):
                # Get coordinates ONLY when button is clicked
                coordinates = geocoding.get_coordinates(city)

                if coordinates is not None:
                    lat, lon = coordinates #unpack coordinates lat, lon
                    
                
                    # Route to the correct function based on selection
                    if report_type == "7-Day Table (Daily)":
                        st.session_state.pdf_path = processor_weekly_table_report(city, lat, lon)
                        
                    elif report_type == "Hourly Graphs":
                        st.session_state.pdf_path = processor_hourly_graph_report(city, lat, lon, ndays)
                        
                    else: # Combined report (table + graphs)
                        st.session_state.pdf_path = processor_combined_report(city, lat, lon)

                    # Check if file was actually created
                    if st.session_state.pdf_path and os.path.exists(st.session_state.pdf_path):
                        st.success("PDF Report was generated successfully!")
                    else:
                        st.error("Could not generate PDF report. Please contact your IT support (check logs for details.)")

               
                else:
                    st.error(f"Could not find coordinates for '{city}'.")
                    
        except Exception as e:
            st.error(f"An error occurred: {e}")


# --- 6. Download Section (OUTSIDE the generate button block) ---
# If a PDF path exists in our "memory" (session_state), show the download button
if st.session_state.pdf_path and os.path.exists(st.session_state.pdf_path):
    st.divider() # Adds a visual line
    st.success("Your report is ready for download!")

    
    with open(st.session_state.pdf_path, "rb") as f:
        st.download_button(
            label="📥 Download PDF Report",
            data=f,
            file_name=os.path.basename(st.session_state.pdf_path),
            mime="application/pdf"
        )
    
    # Clear the path if the user wants to start over
    if st.button("Restart"):
        # Clear the PDF path
        st.session_state.pdf_path = None
        # Clear the text input field
        st.session_state.city_input = "" 
        # Rerun the app to show changes
        st.rerun()
