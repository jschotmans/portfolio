# Intelligent Document Processor


## 1. Description

This cloud-native web application enables users to automatically extract candidate personal details and contact information from multi-format CVs (`.pdf`, `.png`, `.jpg`) into a standardized Excel or CSV file.

> **Privacy Note:** Uploaded documents are processed strictly in memory and are never permanently stored. The examples below use only publicly available CVs sourced from the internet.

The diagram below illustrates how the application processes documents from upload to export:

```mermaid
graph TD
    A("1. Upload CVs (.pdf, .png, .jpg)<br/>via Streamlit UI") --> B("2. Extract Raw Text (OCR)<br/>via Azure Document Intelligence")
    B --> C("3. Parse Personal & Contact Details<br/>via Azure OpenAI (LLM) + System Prompt")
    C --> D("4. Preview Extracted Summary<br/>in Streamlit Dashboard")
    D --> E("5. Export Standardized File<br/>as Excel (.xlsx) or CSV (.csv)")

    style A fill:#f96,stroke:#333,stroke-width:2px,color:#000
    style B fill:#f96,stroke:#333,stroke-width:2px,color:#000
    style C fill:#f96,stroke:#333,stroke-width:2px,color:#000
    style D fill:#f96,stroke:#333,stroke-width:2px,color:#000
    style E fill:#23b809,stroke:#333,stroke-width:2px,color:#000
```

The following fields are extracted from each uploaded CV (returning `None` if a field is not found):

| Category | Extracted Fields |
| :--- | :--- |
| **Personal Details** | First Name *(or Name)*, Middle Name, Last Name, Date of Birth, Nationality |
| **Contact & Location** | Email, Phone Number, Address, Postal Code, City, Country |
| **Mobility** | Has Driving Licence, Type of Driving Licence, Has Car |


## 2. Infrastructure & Key Components

The Azure infrastructure for this project is provisioned using **Terraform** and includes:
* Azure Document Intelligence (OCR processing service)
* Azure OpenAI (LLM service)
* Azure Container App (application hosting)

Both Azure Document Intelligence and Azure OpenAI use keyless authentication via **Microsoft Entra ID**.

### Key Project Files
* `main_idp_streamlit_app.py` — Handles the dashboard UI using the Streamlit library.
* `intelligent_document_processing.Dockerfile` — Builds the **Docker image** deployed to the **Azure Container App**.
* `.github/workflows/idp_deploy.yml` — Automates the **CI/CD deployment** of the application to Azure via GitHub Actions.

The full project structure is shown in the diagram below:

```text
intelligent_document_processing/
├── .streamlit/                         # Streamlit config.toml & secrets.toml for local run (git-ignored)
├── idp_data/                           # Core backend package for document processing
│   ├── __init__.py                     # Marks idp_data as a Python package
│   ├── candidate_profile.py            # Schema defining extracted candidate & contact fields
│   ├── config_loader.py                # Loads application configuration from config.yaml
│   ├── intelligent_document_connector.py # Connects & orchestrates Azure OCR and Azure OpenAI
│   ├── logger_setup.py                 # Configures application logging
│   └── prompt.py                       # System prompt instructing the LLM
├── infrastructure/                     # Terraform files for provisioning Azure infrastructure
├── UI_printscreens/                    # UI screenshots referenced in the README usage guide
├── config.yaml                         # Application configuration parameters
├── main_idp_streamlit_app.py           # Entry point for the Streamlit dashboard UI
├── README.md                           # Project documentation
└── requirements.txt                    # Python package dependencies
```

## 3. Usage Example

### 3.1. Uploading CVs
Below is a screenshot of the web application's User Interface (UI):

![intelligent_document_processing/UI_printscreens/1_UI_start_screen.png](UI_printscreens/1_UI_start_screen.png?raw=true)

The application supports uploading up to **10 files at a time**. If a user accidentally uploads more than 10 files, the application offers two options:
* Manually remove individual files until 10 remain.
* Select a checkbox in the UI to automatically trim the upload down to the first 10 files.

### 3.2. Processing & Progress Tracking
During document processing, a **progress bar** is displayed to indicate how many files have already been processed along with the estimated total processing time:

![intelligent_document_processing/UI_printscreens/2_UI_processing_documents.png](UI_printscreens/2_UI_processing_documents.png?raw=true)

### 3.3. Results Preview & Export
Once processing is complete, a summary preview of the extracted candidate data is displayed. Under **Download options**, the user can export the results as either an **Excel** (`.xlsx`) or **CSV** (`.csv`) file:

![intelligent_document_processing/UI_printscreens/3_UI_preview_processed_documents.png](UI_printscreens/3_UI_preview_processed_documents.png?raw=true)

### 3.4. Watch Demo Video

<p align="center">
  <a href="https://drive.google.com/file/d/1GQ8-0F1xv23_-dK5G0usUCjbWXCHG-z6/view?usp=sharing">
    <img src="thumbnail/play_button.png" alt="Watch Demo Video" width="100">
  </a>
</p>

## 4. How It Works

- **User Interface:** The front-end is built by the `streamlit` package to provide a responsive look and feel.
- **Upload & Connection:** When the user uploads up to 10 CV files and clicks the **Generate Summary** button, the Python file `intelligent_document_connector.py` is triggered to communicate with **Azure Document Intelligence (OCR)** and **Azure OpenAI (LLM)**.
- **Processing:** Azure Document Intelligence extracts the raw text from the uploaded CVs and passes it to the LLM. Using the system prompt defined in the Python file `prompt.py`, the LLM extracts the personal details and contact information specified in the schema within the Python file `candidate_profile.py`. The retrieved data is collected into a **Pandas DataFrame** for structured export and passed back to `main_idp_streamlit_app.py` to display in the UI.
- **Download:** A preview of the summary table is rendered in the browser, and the **Download** button lets the user export it in Excel (`.xlsx`) or CSV (`.csv`) format.
- **Restart:** The **Restart** button clears the session and resets all fields back to their default state.

## 5. Running Locally

### Prerequisites
* **Anaconda** 
* Provisioned **Azure Document Intelligence** and **Azure OpenAI** services
* For local development, store your Azure tenant ID and endpoints in `intelligent_document_processing/.streamlit/secrets.toml`:
  ```toml
  # Example structure
  AZURE_TENANT_ID = "<your-tenant-id>"
  AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT = "https://<your-resource>.cognitiveservices.azure.com/"
  AZURE_OPENAI_ENDPOINT = "https://<your-resource>.services.ai.azure.com/"
  AZURE_OPENAI_DEPLOYMENT= "<model-name>"
  ```

### Step-by-Step Installation

1. Create the virtual environment:
   ```bash
   conda create --name idp python=3.10 -y
   ```

2. Activate the environment:
   ```bash
   conda activate idp
   ```

3. Install dependencies:
   ```bash
   pip install -r intelligent_document_processing/requirements.txt
   ```

4. Run the application locally:
   ```bash
   streamlit run intelligent_document_processing/main_idp_streamlit_app.py
   ```


## 6. LICENSE
Distributed under the MIT License.


## 7. CONTACT
Created by Jeroen Schotmans

GitHub: https://github.com/jschotmans/portfolio
