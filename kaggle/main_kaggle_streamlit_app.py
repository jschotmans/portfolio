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

# --- 1. THEME SELECTION (Top Left Corner) ---
# 2. DEFINE THE DARK THEME ONLY
dark_theme = {
    "bg": "#0E1117",
    "text": "#FAFAFA",
    "sub": "#E0E0E0",  # Bright off-white
    "border": "#3d444d"
}

# 3. THEME SELECTION DROPDOWN (Top Left)# 3. THEME SELECTION DROPDOWN (Top Left)
col_theme, _ = st.columns([0.2, 0.8])
with col_theme:
    theme_mode = st.selectbox(
        "Mode",
        options=["Default", "Dark"],
        index=0
    )

# 4. APPLY THEME CSS
if theme_mode == "Dark":
    t = dark_theme
    st.markdown(f"""
        <style>
        /* A. Main App Background & Text */
        .stApp {{
            background-color: {t['bg']} !important;
            color: {t['text']} !important;
        }}

        /* B. SELECTBOX (CLOSED STATE) */
        .stSelectbox div[data-baseweb="select"] > div {{
            background-color: {t['bg']} !important;
            color: {t['text']} !important;
            border: 1px solid {t['border']} !important;
        }}
        
        .stSelectbox div[data-baseweb="select"] span {{
            color: {t['text']} !important;
        }}

        /* FIX FOR THE DROPDOWN ARROW */
        div[data-baseweb="select"] svg {{
            fill: {t['text']} !important;
            color: {t['text']} !important;
        }}

        /* C. FIX FOR PLACEHOLDERS (HIGH VISIBILITY) */
        div[data-baseweb="select"] > div:first-child > div {{
            color: {t['sub']} !important;
            -webkit-text-fill-color: {t['sub']} !important;
            opacity: 1 !important;
        }}

        div[data-baseweb="select"] [aria-hidden="true"] {{
            color: {t['sub']} !important;
            -webkit-text-fill-color: {t['sub']} !important;
            opacity: 1 !important;
        }}

        [data-baseweb="popover"] input::placeholder {{
            color: {t['sub']} !important;
            -webkit-text-fill-color: {t['sub']} !important;
            opacity: 1 !important;
        }}

        /* D. DROPDOWN LIST (OPEN STATE) */
        [data-baseweb="popover"] [role="listbox"] {{
            background-color: {t['bg']} !important;
            border: 1px solid {t['border']} !important;
        }}

        [data-baseweb="popover"] li {{
            background-color: {t['bg']} !important;
            color: {t['text']} !important;
        }}

        [data-baseweb="popover"] li:hover {{
            background-color: {t['border']} !important; 
            color: {t['text']} !important;
        }}

        /* E. GENERAL UI */
        h1, h2, h3, h4, h5, h6, p, label {{
            color: {t['text']} !important;
        }}
        
        hr {{ border-color: {t['sub']} !important; opacity: 0.3; }}

        /* F. SPINNER FIX (SMOOTH WHITE COMET - NO FLICKER) */
        
        /* 1. Define a smoother animation */
        @keyframes smooth-spin {{
            from {{ transform: rotate(0deg); }}
            to {{ transform: rotate(360deg); }}
        }}

        /* 2. Target the spinner element */
        div[data-testid="stSpinner"] > div {{
            border: none !important;
            width: 40px !important;
            height: 40px !important;
            border-radius: 50% !important;
            
            /* The solid white comet gradient */
            background: conic-gradient(from 0deg, transparent 50%, #FFFFFF 100%) !important;
            
            /* The mask to create the thick ring shape */
            -webkit-mask: radial-gradient(farthest-side, transparent calc(100% - 7px), #fff 0) !important;
            mask: radial-gradient(farthest-side, transparent calc(100% - 7px), #fff 0) !important;
            
            /* --- THE FLICKER FIXES --- */
            will-change: transform !important;       /* Tells browser to use GPU */
            backface-visibility: hidden !important;  /* Prevents painting glitches */
            -webkit-backface-visibility: hidden !important;
            transform-style: preserve-3d !important;
            
            /* Smooth rotation */
            animation: smooth-spin 0.9s linear infinite !important;
            
            /* Subtle glow that doesn't cause lag */
            box-shadow: 0 0 8px rgba(255, 255, 255, 0.3) !important;
        }}

        /* 3. Text styling */
        div[data-testid="stSpinner"] {{
            color: #FFFFFF !important;
            font-family: inherit !important;
            font-weight: 600 !important;
            display: flex !important;
            align-items: center !important;
            gap: 15px !important;
        }}

        /* G. BUTTONS FIX FOR DARK MODE */

        /* 1. GENERATE (Primary) - DISABLED STATE */
        button[kind="primary"]:disabled {{
            background-color: #000000 !important;
            background-image: none !important;
            color: #888888 !important;
            -webkit-text-fill-color: #888888 !important;
            border: 1px solid #333333 !important;
            opacity: 1 !important;
            cursor: not-allowed !important;
        }}

        /* 2. GENERATE & DOWNLOAD - ENABLED STATE */
        button[kind="primary"]:not(:disabled), 
        div[data-testid="stDownloadButton"] button {{
            color: white !important;
            -webkit-text-fill-color: white !important;
            border: 1px solid white !important;
            background-color: transparent !important;
            background-image: none !important;
            transition: all 0.3s ease;
        }}

        /* 3. GENERATE & DOWNLOAD - HOVER (Turn Green) */
        button[kind="primary"]:not(:disabled):hover, 
        div[data-testid="stDownloadButton"] button:hover {{
            background-color: #1E5128 !important; 
            border-color: #1E5128 !important;
            color: white !important;
            -webkit-text-fill-color: white !important;
        }}

        /* --- 4. RESTART BUTTON (Secondary) --- */
        
        /* Default State: Black Background + White Text */
        button[kind="secondary"] {{
            background-color: #000000 !important;
            background-image: none !important;
            color: white !important;
            -webkit-text-fill-color: white !important;
            border: 1px solid white !important;
            transition: all 0.3s ease;
        }}

        /* Hover & Click State: White Background + Black Text */
        button[kind="secondary"]:hover,
        button[kind="secondary"]:active {{
            background-color: white !important;
            background-image: none !important;
            color: black !important;
            -webkit-text-fill-color: black !important; /* Forces black text */
            border-color: white !important;
        }}

        /* H. FOOTER FIX (LIGHT BLUE CAPTION) */
        
        /* Targets the text inside st.caption */
        .stCaption {{
            color: #24ffee !important; /* Sky Blue */
            font-size: 0.9rem !important;
            opacity: 1 !important;
        }}

        /* Targets the hyperlink specifically so it is also Light Blue */
        .stCaption a {{
            color: #24ffee !important;
            text-decoration: underline !important;
            font-weight: 500 !important;
        }}

        .stCaption a:hover {{
            color: #ADD8E6 !important; /* Slightly lighter blue on hover */
        }}
        </style>
    """, unsafe_allow_html=True)


# --- 4. YOUR EXISTING TITLE & APP LOGIC STARTS HERE ---
# st.title("Kaggle Data Pipeline") ...


# --- SET SCROLLBAR VISISBLE IN SELECTION BOXES ---
st.markdown("""
    <style>
    /* 1. Force the container to always show the scrollbar gutter */
    [data-baseweb="popover"] [role="listbox"] {
        overflow-y: scroll !important;
    }

    /* 2. Target any scrollbar that appears inside a popover (dropdown) */
    [data-baseweb="popover"] *::-webkit-scrollbar {
        width: 14px !important; /* Wider, like a sidebar */
        display: block !important;
    }

    /* 3. The Track (the background of the sidebar) */
    [data-baseweb="popover"] *::-webkit-scrollbar-track {
        background: #eeeeee !important; 
        border-radius: 0px !important;
        box-shadow: inset 0 0 5px grey !important; /* Gives it depth */
    }

    /* 4. The Thumb (the moving bar) */
    [data-baseweb="popover"] *::-webkit-scrollbar-thumb {
        background: #0072B2 !important; /* Blue to match your theme */
        border-radius: 0px !important;
    }

    /* 5. Hover effect on the scrollbar handle */
    [data-baseweb="popover"] *::-webkit-scrollbar-thumb:hover {
        background: #005a8d !important;
    }

    /* Firefox Support */
    [data-baseweb="popover"] * {
        scrollbar-width: thick !important;
        scrollbar-color: #0072B2 #eeeeee !important;
    }
    </style>
""", unsafe_allow_html=True)


# --- CUSTOM CSS FOR BUTTON COLORS ---
st.markdown("""
    <style>
    /* --- 1. GENERATE BUTTON (Primary) --- */
    
    /* When NOT READY (Disabled) */
    button[kind="primary"]:disabled {
        background-color: #f0f2f6 !important; /* Standard Gray */
        color: #a0a0a0 !important; /* Muted Text */
        border-color: #d3d3d3 !important;
        cursor: not-allowed;
    }
    
    /* When READY (Enabled) - TURN GREEN IMMEDIATELY */
    button[kind="primary"]:not(:disabled) {
        background-color: #1E5128 !important; /* Dark Green */
        color: white !important;
        border-color: #1E5128 !important;
        transition: transform 0.2s ease;
    }

    /* Optional: Slight pulse or shadow when ready to click, but no color change */
    button[kind="primary"]:not(:disabled):hover {
        opacity: 0.9; /* Slight brightness change just for feedback */
        transform: scale(1.01);
    }

    /* --- 2. DOWNLOAD BUTTON (Stays Green on Hover) --- */
    div[data-testid="stDownloadButton"] button:hover {
        background-color: #1E5128 !important;
        color: white !important;
    }

    /* --- 3. RESTART BUTTON (Secondary) --- */
    button[kind="secondary"]:hover {
        background-color: #f0f2f6 !important; 
        color: black !important;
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

# --- SECTION 1: TYPE OF ANALYSIS ---#

# 1. Define your help text mapping
help_texts = {
    'analysis over time': "**Interannual Trend**: View how electricity prices have changed year-by-year for a specific state.",
    'analysis through seasonality': "**Seasonality**: Analyze price fluctuations across different months to identify seasonal patterns for a specific state/sector combination.",
    'state ranking': "**State Ranking**: Compare all 50 states for a specific year and sector to see which had the highest/lowest prices."
}

# 2. Style your header area
st.header("Type of Analysis")
analysis_type = st.selectbox(
    "Choose the type of analysis you wish to perform:",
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
        chosen_state = st.selectbox("Select a State:", 
                                    options=STATES, 
                                    index=None, 
                                    placeholder="Please choose a state",
                                    disabled=st.session_state.processing,
                                    key=f"state_interannual_{st.session_state.reset_counter}" #Streamlit requires unique key to reset input field
                                    )
        if chosen_state:
            st.info(f"Ready to analyze trends over time for **{chosen_state}**.")

    elif analysis_type == 'analysis through seasonality':
        col1, col2 = st.columns(2)
        with col1:
            chosen_state = st.selectbox("Select a State:", 
                                        options=STATES, 
                                        index=None, 
                                        placeholder="Please choose a state",
                                        disabled=st.session_state.processing,
                                        key=f"state_season_{st.session_state.reset_counter}" #Streamlit requires unique key to reset input field
                                        )
        with col2:
            chosen_sector = st.selectbox("Select a Sector:", 
                                         options=SECTORS, 
                                         index=None, 
                                         placeholder="Please choose a sector",
                                         disabled=st.session_state.processing,
                                         key=f"sector_season_{st.session_state.reset_counter}" #Streamlit requires unique key to reset input field
                                         )
        if chosen_state and chosen_sector:
            st.info(f"Ready to analyze seasonality for **{chosen_state}** in the **{chosen_sector}** sector.")

    elif analysis_type == 'state ranking':
        col1, col2 = st.columns(2)
        with col1:
            chosen_year = st.selectbox("Select a Year:", 
                                       options=YEARS, 
                                       index=None, 
                                       placeholder="Please choose a year",
                                       disabled=st.session_state.processing,
                                       key=f"year_rank_{st.session_state.reset_counter}" #Streamlit requires unique key to reset input field
                                       )
        with col2:
            chosen_sector = st.selectbox("Select a Sector:", 
                                         options=SECTORS, 
                                         index=None, placeholder="Please choose a sector",
                                         disabled=st.session_state.processing,
                                         key=f"sector_rank_{st.session_state.reset_counter}" #Streamlit requires unique key to reset input field
                                         )
        if chosen_year and chosen_sector:
            st.info(f"Ready to rank states for the year **{chosen_year}** in the **{chosen_sector}** sector.")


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
    st.header("Ouput Preview")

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









