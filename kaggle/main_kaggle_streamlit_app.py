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
from kaggle.kaggle_data.kaggle_data_constants import (STATES,
                                                      states_with_no_transportation_sector,
                                                      SECTORS,
                                                      SECTORS_no_transportation, 
                                                      YEARS)





# --- 1. ROBUST CSS LOADING FUNCTION ---
def load_css(file_path):
    # This finds the folder where main.py lives, then looks for the subfolder
    css_file = Path(__file__).parent / file_path
    if css_file.exists():
        with open(css_file) as f:
            st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)
    else:
        st.error(f"CSS file not found at: {css_file}")


# Load the external CSS file
load_css("styling/style_kaggle_webapp.css")

# --- PERSISTENCE (CACHING) LOGIC ---
# This ensures the choice stays even if the page refreshes
if "theme" not in st.session_state:
    st.session_state.theme = st.query_params.get("theme", "Light")

def update_theme_params():
    st.session_state.theme = st.session_state.theme_selector
    st.query_params["theme"] = st.session_state.theme_selector

# --- 3. THEME SELECTION ---
col_theme, _ = st.columns([0.2, 0.8])
with col_theme:
    # We link this to the persistence logic
    theme_mode = st.selectbox(
        "Mode", 
        options=["Light", "Dark"], 
        index=0 if st.session_state.theme == "Light" else 1,
        key="theme_selector",
        on_change=update_theme_params
    )

# --- DYNAMIC VARIABLE INJECTION ---
# We only inject the COLORS here. The "Style" is handled by the .css file.
if theme_mode == "Dark":
    st.markdown("""
        <style>
        :root {
            --bg-color: #0E1117;
            --text-color: #FAFAFA;
            --sub-color: #E0E0E0;
            --border-color: #3d444d;
            --primary-green: #1E5128;
                
            --footer-blue: #FFD700; /* Footer-blue is now YELLOW in Dark Mode */
                
            /* Spinner Variables - Dark */
            --spinner-color: #FFFFFF;
            --spinner-glow: rgba(255, 255, 255, 0.3);
                
            /* Spinner - Comet Look */
            --spinner-size: 20px;
            --spinner-bg: conic-gradient(from 0deg, transparent 50%, #FFFFFF 100%);
            --spinner-mask: radial-gradient(farthest-side, transparent calc(100% - 7px), #fff 0);
            --spinner-border: none;
            --spinner-animation: smooth-spin 0.9s linear infinite;
                
            /* Tooltip settings in dark mode */
            --help-icon-bg: #000000;
            --help-icon-fg: #FFFFFF;
            --tooltip-bg: #000000;
            --tooltip-text: #FFFFFF;
            --tooltip-border: #FFFFFF;
        }
        
         /* Target Bold, Italics, Links, and Bullets to display in yellow in dark mode only */
        strong, b, em, i, a, ul li::marker {
            color: var(--footer-blue) !important;
        }
        </style>
    """, unsafe_allow_html=True)
else:
    st.markdown("""
        <style>
        :root {
            --bg-color: #FFFFFF;
            --text-color: #262730;
            --sub-color: #666666;
            --border-color: #d3d3d3;
            --primary-green: #2E8B57;
            --footer-blue: #0000FF;  /* KEEP: Footer-blue is BLUE in Light Mode */
                
            /* Spinner Variables - Light */
            --spinner-color: #000000;
            --spinner-glow: rgba(0, 0, 0, 0.1);
                
            /* Spinner - Standard Small Black Look */
            --spinner-size: 20px;
            --spinner-bg: none;
            --spinner-mask: none;
            --spinner-border: 2px solid rgba(0,0,0,0.1);
            --spinner-border-top: 2px solid #000000;
            --spinner-icon-anim: smooth-spin 0.6s linear infinite;
                
            /* Tooltip settings in light mode */
            --help-icon-bg: #f0f2f6;
            --help-icon-fg: #262730;
            --tooltip-bg: #FFFFFF;
            --tooltip-text: #262730;
            --tooltip-border: #d3d3d3;
        }
        </style>
    """, unsafe_allow_html=True)



#---------------------------
# Define Callback functions
#---------------------------

# --- Define the Reset Function (The Callback) ---
def reset_app():
    # This runs BEFORE the script renders anything
    st.session_state.pdf_path = None
    st.session_state.current_fig = None
    st.session_state.processing = False
    st.session_state.reset_counter += 1 #this line resets the UI to default state

# --- Initialize session states ---
if 'reset_counter' not in st.session_state:
    st.session_state.reset_counter = 0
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
st.title("Azure-Native US Electricity Price Analytics")
st.markdown("### An End-to-End Data Pipeline & Visualization Tool")
st.divider()

# Introduction to the user
st.info("""
    This interactive dashboard allows you to explore and gain insights into historical electricity price trends 
    across the United States between **2001 and 2023**. 

    All trends are expressed in **Real Prices** (inflation-adjusted) to provide a meaningful 
    comparison of purchasing power over time.

    **You can generate three different types of analysis:**
    *   **Track** _price evolution year-over-year._
    *   **Identify** _seasonal fluctuations._
    *   **Compare** _price rankings for a chosen sector across different states._
    """)


# --- SECTION 1: TYPE OF ANALYSIS ---#

# 1. Define your help text mapping
help_texts = {
    'analysis over time': "**Interannual Trend**: View how electricity prices have changed year-by-year for a specific state.",
    'analysis through seasonality': "**Seasonality**: Analyze price fluctuations across different months to identify seasonal patterns for a specific state/sector combination.",
    'state ranking': (
        "**State Ranking**: Compare all 50 states* for a specific year and sector "
        "to see which had the highest/lowest price changes.\n\n"
        "*: _The transportation sector is not available for each state. "
        "If you choose the transportation sector below, the resulting graph "
        "will contain less than 50 states._"
        )
    }

# 2. Style your header area
st.header("Type of Analysis")
analysis_type = st.selectbox(
    "Analysis:",
    options=list(help_texts.keys()),
    index=None,  
    placeholder="Please select an analysis type",
    help="Select a method to visualize historical US electricity data. Detailed descriptions appear after selection.",
    disabled=st.session_state.processing,
    key=f"analysis_type_{st.session_state.reset_counter}"  #Streamlit requires unique key to reset input field
)


# 3. The "Unfolding" Logic
# Everything below only appears once analysis_type is NOT None
if analysis_type:
    st.divider()

    # Show the specific description for the chosen analysis
    st.info(help_texts[analysis_type])

    # Initialize Section 2 variables
    chosen_state = None
    chosen_sector = None
    chosen_year = None
    is_ready = False

# --- SECTION 2: INPUT FIELDS ---

    st.header("Input Fields")

    # Logic based on selection
    if analysis_type == 'analysis over time':
        chosen_state = st.selectbox("State:", 
                                    options=STATES, 
                                    index=None, 
                                    placeholder="Please choose a state",
                                    disabled=st.session_state.processing,
                                    key=f"state_interannual_{st.session_state.reset_counter}" #Streamlit requires unique key to reset input field
                                    )

    elif analysis_type == 'analysis through seasonality':
        col1, col2 = st.columns(2)
        with col1:
            chosen_state = st.selectbox("State:", 
                                        options=STATES, 
                                        index=None, 
                                        placeholder="Please choose a state",
                                        disabled=st.session_state.processing,
                                        key=f"state_season_{st.session_state.reset_counter}" #Streamlit requires unique key to reset input field
                                        )
            if chosen_state in states_with_no_transportation_sector:
                 with col2:
                    chosen_sector = st.selectbox("Sector:", 
                                                options=SECTORS_no_transportation, 
                                                index=None, 
                                                placeholder="Please choose a sector",
                                                disabled=st.session_state.processing,
                                                key=f"sector_season_{st.session_state.reset_counter}" #Streamlit requires unique key to reset input field
                                                )
                    st.info(f"The transportation sector is not available for **{chosen_state}**.")
            else:
                 
                with col2:
                    chosen_sector = st.selectbox("Sector:", 
                                                options=SECTORS, 
                                                index=None, 
                                                placeholder="Please choose a sector",
                                                disabled=st.session_state.processing,
                                                key=f"sector_season_{st.session_state.reset_counter}" #Streamlit requires unique key to reset input field
                                                )

    elif analysis_type == 'state ranking':
        col1, col2 = st.columns(2)
        with col1:
            chosen_year = st.selectbox("Year:", 
                                       options=YEARS, 
                                       index=None, 
                                       placeholder="Please choose a year",
                                       disabled=st.session_state.processing,
                                       key=f"year_rank_{st.session_state.reset_counter}" #Streamlit requires unique key to reset input field
                                       )
        with col2:
            chosen_sector = st.selectbox("Sector:", 
                                         options=SECTORS, 
                                         index=None, placeholder="Please choose a sector",
                                         disabled=st.session_state.processing,
                                         key=f"sector_rank_{st.session_state.reset_counter}" #Streamlit requires unique key to reset input field
                                         )


  # Check if we are ready to show the button
    if analysis_type == 'analysis over time':
        is_ready = chosen_state is not None
    elif analysis_type == 'analysis through seasonality':
        is_ready = (chosen_state is not None) and (chosen_sector is not None)
    elif analysis_type == 'state ranking':
        is_ready = (chosen_year is not None) and (chosen_sector is not None)


    # --- SECTION 3: EXECUTION ---

    # The generate button is disabled if: 1. Processing is happening OR 2. Selection is incomplete
    button_disabled = st.session_state.processing or not is_ready


    if st.button("Generate Graph", type="primary", on_click=start_processing, disabled=button_disabled):

            # Reset previous path so old reports don't show up if this one fails
            st.session_state.pdf_path = None 
            st.session_state.current_fig = None 

            try:
                with st.spinner("Retrieving data and generating graph. This may take a few seconds..."):
                    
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
    st.header("Output Preview")

    if st.session_state.current_fig is None:
        # This only shows BEFORE a graph is generated
        st.caption("A visual preview of your graph will appear here once the data retrieval is completed.")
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
st.caption("Powered by [Kaggle - Electricity Prices Open Dataset](https://www.kaggle.com/datasets/alistairking/electricity-prices)")









