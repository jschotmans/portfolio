import pandas as pd
from sqlalchemy import create_engine
import urllib
import os

from kaggle.kaggle_data.load_csv_files import load_csv_file
# Libraries for Azure Key Vault
from azure.identity import DefaultAzureCredential
from azure.keyvault.secrets import SecretClient

# --- 1. CONNECTION SETTINGS ---
# A. Key Vault Details (From the Terraform Template)
vault_url = "https://kg-elec-prices-995716.vault.azure.net/" 

# B. Authenticate and Fetch Secret
# This uses your 'az login' credentials automatically
credential = DefaultAzureCredential()
client = SecretClient(vault_url=vault_url, credential=credential)

print("Fetching password from Key Vault...")
# 'sql-admin-password' matches the name in the Terraform Section 5
sql_password = client.get_secret("sql-admin-password").value

# C. Database Details
server = 'sql-server-electricity-prices-jsc.database.windows.net'
database = 'db-electricity-prices'
username = 'sqladmin' # This must match Section 6 of the Terraform
driver = '{ODBC Driver 18 for SQL Server}'

# D. Create the connection string
# We wrap the password in {} to handle special characters (like ; or @) 
# which are common in random passwords.
params = urllib.parse.quote_plus(
    f"DRIVER={driver};"
    f"SERVER={server};"
    f"DATABASE={database};"
    f"UID={username};"
    f"PWD={{{sql_password}}};" # Note the triple braces: result is {password}
    f"Encrypt=yes;"
    f"TrustServerCertificate=yes;" # Required if not using a private link
    "Connection Timeout=30;"
)

engine = create_engine(f"mssql+pyodbc:///?odbc_connect={params}")

# --- 2. LOAD YOUR CSV FILES ---
# Get the absolute path to the directory where the upload_data_to_az_sql_db.py is located
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

df1 = load_csv_file(SCRIPT_DIR=SCRIPT_DIR, file_name="clean_data_electricity_prices_us.csv")
df2 = load_csv_file(SCRIPT_DIR=SCRIPT_DIR, file_name="CPIAUCSL_2001_to_2023.csv")

#df1 = pd.read_csv("kaggle/input_data/clean_data_electricity_prices_us.csv", encoding='utf-8')
#df2 = pd.read_csv("kaggle/input_data/CPIAUCSL_2001_to_2023.csv", encoding='utf-8')

print("Both tables are loaded into memory successfully.")

# --- 3. UPLOAD TO AZURE SQL ---
# 'name' is what the table will be called in your database
# 'if_exists=replace' will create the table if it doesn't exist, 
# or overwrite it if you run the script again.

try:
    print("Uploading table clean data electricity prices...")
    df1.to_sql('clean_data_electricity_prices_us', engine, if_exists='replace', index=False, chunksize=1000)
    
    print("Uploading table inflation values...")
    df2.to_sql('CPIAUCSL_2001_to_2023', engine, if_exists='replace', index=False, chunksize=1000)
    
    print("Success! Both tables are now in Azure SQL Database.")

except Exception as e:
    print(f"An error occurred: {e}")