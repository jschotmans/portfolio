import pandas as pd
import urllib 
from sqlalchemy import create_engine, text
from azure.identity import DefaultAzureCredential
from azure.keyvault.secrets import SecretClient

# 1. Key Vault Configuration
vault_uri = "https://kg-elec-prices-995716.vault.azure.net/"
credential = DefaultAzureCredential()
client = SecretClient(vault_url=vault_uri, credential=credential)

# 2. Get the password from Key Vault
# NOTE: "sql-admin-password" is the NAME of the secret in the vault
secret = client.get_secret("sql-admin-password")
db_password = secret.value


# 3. Connect to SQL-db
server = 'sql-server-electricity-prices-jsc.database.windows.net'
database = 'db-electricity-prices'
username = 'sqladmin'
driver = '{ODBC Driver 18 for SQL Server}'


# 4. Create the Connection String
# (Notice we use quote_plus to ensure special characters in passwords don't break the URL)
params = urllib.parse.quote_plus(
    f'DRIVER={driver};'
    f'SERVER={server};'
    f'DATABASE={database};'
    f'UID={username};'
    f'PWD={db_password};'
    f'Encrypt=yes;'
    f'TrustServerCertificate=no;'
)

# 5. Create the SQLAlchemy Engine
# This replaces the raw pyodbc connection for pandas
conn_str = f"mssql+pyodbc:///?odbc_connect={params}"
engine = create_engine(conn_str)

def get_azure_sql_data():
    try:
        query = "SELECT * FROM tbl_InflationAdjustedPrices_gold_Snapshot"
        
        # Connect using the SQLAlchemy engine
        with engine.connect() as conn:
            # Access the underlying pyodbc cursor to set arraysize
            cursor = conn.connection.cursor()
            cursor.arraysize = 20000  # Fetch 20000 rows at a time instead of the default (usually 1)
            
            cursor.execute(query)
            rows = cursor.fetchall()
            
            df = pd.DataFrame.from_records(rows, columns=[column[0] for column in cursor.description])
            return df
        
    except Exception as e:
        print(f"Error connecting to database: {e}")
        return None


# Execute
if __name__ == '__main__':
    
    df_final = get_azure_sql_data()
    print(df_final.head())

