import pandas as pd
from sqlalchemy import create_engine
import urllib
import os
from kaggle.kaggle_data.load_csv_files import load_csv_file
from azure.identity import DefaultAzureCredential
from azure.keyvault.secrets import SecretClient

# --- 1. CONNECTION SETTINGS ---

# A. First try to get credentials from Environment Variables (set by Terraform)
# Most reliable method in a CI/CD pipeline
server = os.getenv('DB_SERVER', 'sql-server-electricity-prices-jsc2.database.windows.net')
database = os.getenv('DB_NAME', 'db-electricity-prices')
username = os.getenv('DB_USER', 'sqladmin')
sql_password = os.getenv('DB_PASSWORD') # This comes from Terraform's environment block

# B. Fallback to Key Vault if Environment Variable is missing
if not sql_password:
    print("DB_PASSWORD env var not found. Fetching from Key Vault...")
    vault_url = "https://kg-elec-prices-995716.vault.azure.net/"
    credential = DefaultAzureCredential()
    client = SecretClient(vault_url=vault_url, credential=credential)
    sql_password = client.get_secret("sql-admin-password").value

driver = '{ODBC Driver 18 for SQL Server}'

# C. Create the connection string

connection_string = (
    f"DRIVER={driver};"
    f"SERVER={server};"
    f"DATABASE={database};"
    f"UID={username};"
    f"PWD={{{sql_password}}};" # Triple braces {{{ }}} result in {password} - necessary for Driver 18 special chars
    "Encrypt=yes;"
    "TrustServerCertificate=yes;" # Required if not using a private link
    "Connection Timeout=30;"
)

params = urllib.parse.quote_plus(connection_string)

# D. Create engine with fast_executemany=True
engine = create_engine(
    f"mssql+pyodbc:///?odbc_connect={params}", 
    fast_executemany=True
)

# --- 2. LOAD YOUR CSV FILES ---
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

print("Loading CSV files...")
df1 = load_csv_file(SCRIPT_DIR=SCRIPT_DIR, file_name="clean_data_electricity_prices_us.csv")
df2 = load_csv_file(SCRIPT_DIR=SCRIPT_DIR, file_name="CPIAUCSL_2001_to_2023.csv")

print("Both source tables are loaded into memory successfully.")

# --- 3. UPLOAD TO AZURE SQL ---
try:
    # Set chunksize to 10,000 because fast_executemany is enabled
    print("Uploading table clean_data_electricity_prices_us (this may take a few minutes)...")
    df1.to_sql('clean_data_electricity_prices_us', engine, if_exists='replace', index=False, chunksize=10000)
    
    print("Uploading table CPIAUCSL_2001_to_2023...")
    df2.to_sql('CPIAUCSL_2001_to_2023', engine, if_exists='replace', index=False, chunksize=10000)
    
    print("Data pipeline completed successfully.")

except Exception as e:
    print(f"An error occurred during data upload: {e}.")
    # Raise the error so Terraform 'set -e' detects the failure
    raise