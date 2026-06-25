import sys
from pathlib import Path

# 1. Locate the 'portfolio' directory (the one containing the 'kaggle' folder)
# __file__ is this script
# .parent is the 'kaggle' folder
# .parent.parent is the 'portfolio' folder
root_dir = Path(__file__).resolve().parent.parent
if str(root_dir) not in sys.path:
    sys.path.append(str(root_dir))


import streamlit as st
import os

#custom imports
from kaggle.kaggle_data.processor import (processor_interannual_trend,
                                        processor_interseasonal_trend,
                                        processor_state_ranking
                                        )   


#---------------------------
# Define Callback functions
#---------------------------

# --- Define the Reset Function (The Callback) ---
def reset_app():
    # This runs BEFORE the script renders anything
    st.session_state.pdf_path = None
    st.session_state.current_fig = None
    st.session_state.processing = False

# --- Initialize session states ---
if 'processing' not in st.session_state:
    st.session_state.processing = False
if "current_fig" not in st.session_state:
    st.session_state.current_fig = None
if "pdf_path" not in st.session_state:
    st.session_state.pdf_path = None


def start_processing():
    st.session_state.processing = True




# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="Kaggle Data Pipeline",
    page_icon="⚡", 
    layout="wide"
)

# --- TITLE & SUBTITLE ---
st.title("Kaggle Data Pipeline")
st.markdown("### Historical Electricity Price Analyzer for United States of America")
st.divider()

# --- CONSTANTS / DATA OPTIONS ---
STATES = [
    "Alabama", "Alaska", "Arizona", "Arkansas", "California", "Colorado", "Connecticut", 
    "Delaware", "Florida", "Georgia", "Hawaii", "Idaho", "Illinois", "Indiana", "Iowa", 
    "Kansas", "Kentucky", "Louisiana", "Maine", "Maryland", "Massachusetts", "Michigan", 
    "Minnesota", "Mississippi", "Missouri", "Montana", "Nebraska", "Nevada", "New Hampshire", 
    "New Jersey", "New Mexico", "New York", "North Carolina", "North Dakota", "Ohio", 
    "Oklahoma", "Oregon", "Pennsylvania", "Rhode Island", "South Carolina", "South Dakota", 
    "Tennessee", "Texas", "Utah", "Vermont", "Virginia", "Washington", "West Virginia", 
    "Wisconsin", "Wyoming"
]

SECTORS = ['residential', 'commercial', 'transportation', 'industrial']
YEARS = list(range(2001, 2023))

# --- SECTION 1: TYPE OF ANALYSIS ---
st.header("Type of Analysis")
analysis_type = st.selectbox(
    "Choose the type of analysis you wish to perform:",
    options=['analysis over time', 'analysis through seasonality', 'state ranking'],
    index=0
)

st.divider()

# --- SECTION 2: INPUT FIELDS ---
st.header("Select a field for analysis")

# Logic based on selection
if analysis_type == 'analysis over time':
    chosen_state = st.selectbox("Select a State:", options=STATES)
    st.info(f"Ready to analyze trends over time for **{chosen_state}**.")

elif analysis_type == 'analysis through seasonality':
    col1, col2 = st.columns(2)
    with col1:
        chosen_state = st.selectbox("Select a State:", options=STATES)
    with col2:
        chosen_sector = st.selectbox("Select a Sector:", options=SECTORS)
    st.info(f"Ready to analyze seasonality for **{chosen_state}** in the **{chosen_sector}** sector.")

elif analysis_type == 'state ranking':
    col1, col2 = st.columns(2)
    with col1:
        chosen_year = st.selectbox("Select a Year:", options=YEARS)
    with col2:
        chosen_sector = st.selectbox("Select a Sector:", options=SECTORS)
    st.info(f"Ready to rank states for the year **{chosen_year}** in the **{chosen_sector}** sector.")



# --- EXECUTION ---
# The generate button is disabled if:
# 1. The script is currently processing
button_disabled = st.session_state.processing


if st.button("Generate Analysis", on_click=start_processing, disabled=button_disabled):

        # Reset previous path so old reports don't show up if this one fails
        st.session_state.pdf_path = None 
        st.session_state.current_fig = None 

        try:
            with st.spinner("Retrieving data and generating graph. This may take 30 seconds..."):
                
                # Route to the correct function based on selection: Unpack BOTH the figure and the path from the processor.py

                if analysis_type == 'analysis over time':
                        path, fig = processor_interannual_trend(chosen_state = chosen_state)
                
                elif analysis_type == 'analysis through seasonality':
                        path, fig = processor_interseasonal_trend(chosen_state= chosen_state, chosen_sector = chosen_sector)

                elif analysis_type == 'state ranking':
                        path, fig = processor_state_ranking(chosen_year = chosen_year, chosen_sector = chosen_sector)
                
                else:
                        st.error("Could not generate PDF graph. Please contact your IT support (check logs for details.)")
                
                # Save them to session state
                st.session_state.current_fig = fig
                st.session_state.pdf_path = path
        
        except Exception as e:
            st.error(f"An error occurred: {e}")
        
        finally:
            st.session_state.processing = False


# --- SECTION 4: DISPLAY RESULTS ---
st.header("Result Visualization")

if st.session_state.current_fig is None:
    # This only shows BEFORE a graph is generated
    st.write("A visual preview of your graph will appear here.")
else:
    # This shows AFTER a graph is generated
    st.pyplot(st.session_state.current_fig)
    
    if st.session_state.pdf_path and os.path.exists(st.session_state.pdf_path):
        # Place buttons side-by-side
        col_btn1, col_btn2 = st.columns([1, 6])
        with col_btn1:
            with open(st.session_state.pdf_path, "rb") as f:
                st.download_button(
                    label="Download PDF Graph",
                    data=f,
                    file_name=os.path.basename(st.session_state.pdf_path),
                    mime="application/pdf"
                )
        with col_btn2:
            st.button("Restart", on_click=reset_app)

st.markdown("---")
st.caption("Powered by [Kaggle - Open Datasets and Machine Learning](https://www.kaggle.com/datasets)")









