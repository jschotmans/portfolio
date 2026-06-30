import streamlit as st

def inject_theme_css(theme_mode):
    """
    Handles the dynamic injection of CSS variables based on the selected theme.
    """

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