#!/usr/bin/env

# --- Imports ---
import streamlit as st
import os
from open_meteo_data.processor import (processor_weekly_table_report, 
                                       processor_hourly_graph_report, 
                                       processor_combined_report
                                       )




st.set_page_config(page_title="Weather Report Generator", page_icon="🌤️")

st.title("Weather Report Generator")
st.markdown("Enter details below to generate a PDF weather forecast report.")

# --- 1. User Inputs (Manual Entry) ---
st.header("1. Location Details")
city = st.text_input(
label="City Name", 
placeholder="e.g. London",
help="Enter the name of the city for which you like to receive a weather forecast report."
)

col1, col2 = st.columns(2)

with col1:
    lat = st.number_input(
        label="Latitude", 
        min_value=-90.0, 
        max_value=90.0, 
        value=0.0, 
        format="%.2f",
        help="Geographical decimal value between -90 and 90."
    )

with col2:
    lon = st.number_input(
        label="Longitude", 
        min_value=-180.0, 
        max_value=180.0, 
        value=0.0, 
        format="%.2f",
        help="Geographical decimal value between -180 and 180."
    )


# --- 2. Report Type Selection ---
st.header("2. Report Options")
report_type = st.selectbox(
    "Select Report Type",
    ["7-Day Table (Daily)", "Hourly Graphs", "Combined (Table + Hourly Graphs)"]
)

# --- 3. Dynamic Slider ---
# Only show the slider if the user picks Graphs
ndays = 7
if report_type == "Hourly Graphs":
    ndays = st.slider("Number of days for hourly data", 1, 7, 3)
else:
    st.info("The Table report is a standard 7-day forecast.")

# --- 4. Execution ---
if st.button("Generating Report"):
    try:
        with st.spinner("Fetching data and generating PDF report..."):
            
            # Route to the correct function based on selection
            if report_type == "7-Day Table (Daily)":
                pdf_path = processor_weekly_table_report(city, lat, lon)
                
            elif report_type == "Hourly Graphs":
                pdf_path = processor_hourly_graph_report(city, lat, lon, ndays)
                
            else: # Combined report (table + graphs)
                pdf_path = processor_combined_report(city, lat, lon)

            # Check if file was actually created
            if pdf_path and os.path.exists(pdf_path):
                st.success("Report was generated successfully!")
                
                with open(pdf_path, "rb") as f:
                    st.download_button(
                        label="Download PDF Report",
                        data=f,
                        file_name=os.path.basename(pdf_path),
                        mime="application/pdf"
                    )
            else:
                st.error("The PDF was not created. Check logs for details.")
                
    except Exception as e:
        st.error(f"An error occurred: {e}")