import io
import os
import streamlit as st
import pandas as pd
from datetime import date
from intelligent_document_processing.idp_data.logger_setup import setup_logging
from intelligent_document_processing.idp_data.config_loader import (load_config, 
                                                                    get_project_root)
from intelligent_document_processing.idp_data.intelligent_document_connector import (extract_text_from_file, 
                                                                                     extract_candidate_data, 
                                                                                     save_summary_csv_locally)





# Azure Container Apps automatically sets the 'CONTAINER_APP_NAME' env variable
# If main script runs locally, a summary.csv will be saved under processed_output folder
IS_LOCAL = "CONTAINER_APP_NAME" not in os.environ

# ================
# Enable logging
# ================

# 1. Load Configuration
config = load_config()
BASE_DIR = get_project_root()

# 2. Initialize Logging FIRST (so we can log any setup errors)
logger = setup_logging()

# 3. Check if the session is already initialized
if "system_initialized" not in st.session_state:
    logger.info("--- System Initialized ---\n\n")
    st.session_state["system_initialized"] = True


# ====================
# STREAMLIT FRONTEND
# ====================
st.set_page_config(page_title="IDP", layout="wide")
st.title("Intelligent Document Processor")
st.markdown("Upload maximum 10 Curriculum Vitae files (`.pdf`, `.jpeg`, `.png`).")

# Initialize session state for the dataframe
if "extracted_df" not in st.session_state:
    st.session_state["extracted_df"] = None

# File uploader (Max 10 files) - file formats are automatically checked by streamlit
uploaded_files = st.file_uploader(
     "Please choose your file(s):", 
    type=["pdf", "png", "jpeg", "jpg"], 
    accept_multiple_files=True
)


if uploaded_files:
    if len(uploaded_files) > 10:
        st.warning(f"You uploaded {len(uploaded_files)} files. The maximum number is 10 files.")
        
        # Give the user an easy choice
        trim = st.checkbox(f"Select this checkbox to only process the first 10 files and ignore the last {len(uploaded_files) - 10} file(s).")
        
        if trim:
            files_to_process = uploaded_files[:10]
            st.info(f"Ready to process 10 files.")
        else:
            st.caption("Or remove excess files manually by clicking the **✖** icon next to any file in the uploader above.")
            files_to_process = None
    else:
        files_to_process = uploaded_files
        st.info(f"{len(files_to_process)} file(s) ready to process.")

    # Only show the Extract button if we have a valid list (<= 10)
    if files_to_process:
        if st.button("Generate Summary", type="primary"):
            records = []
            progress_bar = st.progress(0)
            status_text = st.empty()
            total_files = len(uploaded_files)
            progress_pct = 0


            records = []
            failed_files = []  # Track files that ran into errors
            total_files = len(uploaded_files)

            for index, file in enumerate(uploaded_files):

                # Initiate text and progress bar
                status_text.text(f"Processing files: {progress_pct}%. This might take 1-2 minutes..")

                try:
                    # 1. Keyless OCR Extraction
                    file_bytes = file.read()
                    raw_text = extract_text_from_file(file_bytes)
                    
                    if not raw_text.strip():
                        raise ValueError("OCR extracted no text. The document may be blank or corrupt.")

                    # 2. Keyless Structured LLM Extraction
                    extracted_data = extract_candidate_data(raw_text)
                    extracted_data["file_name"] = file.name
                    
                    records.append(extracted_data)

                except Exception as e:
                    # Catch failure for this specific file and continue the loop
                    error_msg = str(e)
                    failed_files.append((file.name, error_msg))
                    logger.error(f"Failed to process {file.name}: {error_msg}")

                # Update progress bar (advances whether it succeeded or failed)
                progress_bar.progress((index + 1) / total_files)

                # Calculate progress as a float between 0.0 and 1.0
                current_progress = (index + 1) / total_files
                progress_pct = int(current_progress * 100)

                # Update text and progress bar
                status_text.text(f"Processing files: {progress_pct}%. This might take 1-2 minutes..")

               
            # Ensure progress bar hits 100% and clear status text
            progress_bar.progress(1.0)
            status_text.empty()

            # 3. Build & Format DataFrame only if at least one file succeeded
            if records:
                df = pd.DataFrame(records)
                
                column_mapping = {
                    "file_name": "File Name",
                    "first_name": "Name",
                    "middle_name": "Middle Name",
                    "last_name": "Last Name",
                    "date_of_birth": "Date of Birth",
                    "address": "Address",
                    "postal_code": "Postal Code",
                    "city": "City",
                    "country": "Country",
                    "nationality": "Nationality",
                    "phone_number": "Phone Number",
                    "email": "Email",
                    "has_driving_licence": "Driving Licence",
                    "type_driving_licence": "Type Of Driving Licence",
                    "has_car": "Private Car"
                }
                
                ordered_cols = [col for col in column_mapping.keys() if col in df.columns]
                df = df[ordered_cols].rename(columns=column_mapping)

                # AUTO-SAVE LOCALLY
                if IS_LOCAL:
                    saved_path = save_summary_csv_locally(df)
                    logger.info(f"Saved a local copy of summmary.csv to: `{saved_path}`")

                # Store in session state to persist across format selections
                st.session_state["extracted_df"] = df

                # Provide smart user feedback based on failure count
                if failed_files:
                    st.warning(f"Processed {len(records)} file(s) successfully, but {len(failed_files)} file(s) failed:")
                    for fname, reason in failed_files:
                        st.caption(f"• **{fname}**: {reason}")
                else:
                    st.success("All files are processed successfully.")

            else:
                # If every single file failed
                st.error("None of the uploaded files could be processed.")
                for fname, reason in failed_files:
                    st.caption(f"• **{fname}**: {reason}")


# Display Results and Download Options
if st.session_state["extracted_df"] is not None:
    df_result = st.session_state["extracted_df"]
    
    st.subheader("Summary Preview")
    st.dataframe(df_result, use_container_width=True)
    
    st.subheader("Download Options")
    export_format = st.radio(
        "Choose a file format:",
        options=[".xlsx (Excel)", ".csv"],
        horizontal=True
    )
    
    if export_format == ".xlsx (Excel)":
        buffer = io.BytesIO()
        with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
            df_result.to_excel(writer, index=False, sheet_name="Applicant Contact Details")
        buffer.seek(0)

        st.markdown("""
        <style>
        /* Target the download button */
        div.stDownloadButton > button {
            transition: all 0.3s ease-in-out; /* Smooth transition */
        }

        /* Change color to green on hover */
        div.stDownloadButton > button:hover {
            background-color: #28a745 !important; /* Green background */
            color: white !important;              /* White text */
            border-color: #28a745 !important;      /* Matching green border */
        }

        /* Optional: Keep it green when clicked */
        div.stDownloadButton > button:active {
            background-color: #218838 !important; /* Slightly darker green */
            border-color: #1e7e34 !important;
        }
        </style>
        """, unsafe_allow_html=True)
        
        st.download_button(
            label="Download Excel (.xlsx)",
            data=buffer,
            file_name=f"summary_{date.today()}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
    else:
        csv_data = df_result.to_csv(index=False, encoding="utf-8-sig")


        st.markdown("""
        <style>
        /* Target the download button */
        div.stDownloadButton > button {
            transition: all 0.3s ease-in-out; /* Smooth transition */
        }

        /* Change color to green on hover */
        div.stDownloadButton > button:hover {
            background-color: #28a745 !important; /* Green background */
            color: white !important;              /* White text */
            border-color: #28a745 !important;      /* Matching green border */
        }

        /* Optional: Keep it green when clicked */
        div.stDownloadButton > button:active {
            background-color: #218838 !important; /* Slightly darker green */
            border-color: #1e7e34 !important;
        }
        </style>
        """, unsafe_allow_html=True)
        
        st.download_button(
            label="Download CSV (.csv)",
            data=csv_data,
            file_name=f"summary_{date.today()}.csv",
            mime="text/csv"
        )


    logger.info("\n\n--- Program Finished ---")