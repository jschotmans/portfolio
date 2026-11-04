import streamlit as st
import pandas as pd
import os
import yaml
from datetime import datetime
from pathlib import Path

# Azure Identity & Document Intelligence
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from azure.ai.documentintelligence import DocumentIntelligenceClient
from langchain_openai import AzureChatOpenAI
from intelligent_document_processing.idp_data.candidate_profile import CandidateProfile
from intelligent_document_processing.idp_data.prompt import create_prompt


# Find project directory and load config.yml
BASE_DIR = Path(__file__).resolve().parent.parent

# If config.yml is in intelligent_document_processing:
config_path = BASE_DIR / "config.yaml"

with open(config_path, "r") as file:
    config = yaml.safe_load(file)

# Read the output path from YAML
OUTPUT_FOLDER = config["paths"]["output_path"]

# ========================================================
# 1. FETCH SECRETS AUTOMATICALLY FROM secrets.toml
# ========================================================

def get_secret(key: str, default=None):
    """
    1. Checks OS environment variables first (for Azure Container Apps).
    2. Falls back to st.secrets (for local development with secrets.toml).
    """
    if key in os.environ:
        return os.environ[key]
    try:
        return st.secrets[key]
    except Exception:
        return default

# Read configuration values
TENANT_ID          = get_secret("AZURE_TENANT_ID")
DOC_INTEL_ENDPOINT = get_secret("AZURE_DOC_INTEL_ENDPOINT")
OPENAI_ENDPOINT    = get_secret("AZURE_OPENAI_ENDPOINT")
OPENAI_DEPLOYMENT  = get_secret("AZURE_OPENAI_DEPLOYMENT", default="gpt-5-mini")


# ========================================================
# 2. SHARED ENTRA ID CREDENTIAL & TOKEN PROVIDER
# ========================================================

# 2. Inject into environment variables if present

if TENANT_ID :
    os.environ["AZURE_TENANT_ID"] = TENANT_ID 

credential = DefaultAzureCredential()

token_provider = get_bearer_token_provider(
    credential, 
    "https://cognitiveservices.azure.com/.default"
)

# ==========================================
# 3. HELPER FUNCTIONS (KEYLESS AUTH)
# ==========================================
def extract_text_from_file(file_bytes: bytes) -> str:
    """Uses Azure Document Intelligence (OCR) via Entra ID (No API Key)."""
    
    # Authenticate directly with the Entra ID credential object
    client = DocumentIntelligenceClient(
        endpoint=DOC_INTEL_ENDPOINT, 
        credential=credential
    )
    
    poller = client.begin_analyze_document("prebuilt-read", body=file_bytes)
    result = poller.result()
    return result.content or ""

def extract_candidate_data(raw_text: str) -> dict:
    """Uses LangChain + Azure OpenAI via Entra ID Token Provider (No API Key)."""


    endpoint = OPENAI_ENDPOINT 
    deployment = OPENAI_DEPLOYMENT
    
    # Generate the Azure Cognitive Services Bearer token provider
    token_provider = get_bearer_token_provider(
        credential, 
        "https://cognitiveservices.azure.com/.default"
    )
    
    llm = AzureChatOpenAI(
        azure_endpoint=endpoint,
        azure_deployment=deployment,
        api_version="2025-04-01-preview",
        azure_ad_token_provider=token_provider,  # Using Entra ID Token Provider
        temperature=1.0
    )
    
    structured_llm = llm.with_structured_output(CandidateProfile)

    prompt = create_prompt(raw_text)
    
    parsed: CandidateProfile = structured_llm.invoke(prompt)
    return parsed.model_dump()

def save_summary_csv_locally(df: pd.DataFrame) -> str:
    # 1. Resolve path from config.yml relative to project
    target_dir = Path(OUTPUT_FOLDER)
    
    # If the path in YAML is relative, ensure it resolves correctly
    if not target_dir.is_absolute():
        # Anchors it to your repo directory
        target_dir = BASE_DIR / target_dir.name  # points to intelligent_document_processing/processed_output
    
    # 2. Ensure the folder exists
    target_dir.mkdir(parents=True, exist_ok=True)
    
    # 3. Create timestamped CSV
    timestamp = datetime.now().strftime("%Y%m%d_%Hh%Mm%Ss")
    file_path = target_dir / f"summary_{timestamp}.csv"
    
    # 4. Save file
    df.to_csv(file_path, index=False, encoding="utf-8-sig")
    
    return str(file_path)

