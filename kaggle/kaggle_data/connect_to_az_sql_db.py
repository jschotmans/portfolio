import pandas as pd
import urllib
import os
from sqlalchemy import create_engine
from dotenv import load_dotenv
# The azure.identity and azure.keyvault are removed since Terraform handles this now

#Function to load variables from .env if the file exists for local testing
#In Azure, this line does nothing because .env is not there (part of .gitignore files),
#so it falls back on the Azure envrionment variables (Terraform)
load_dotenv()

def get_azure_sql_data():
    try:
        # 1. Get credentials from Environment (Set by Terraform)
        # These are much faster than calling Key Vault at runtime
        server   = os.getenv("DB_SERVER")
        database = os.getenv("DB_NAME")
        username = os.getenv("DB_USER")
        db_password = os.getenv("DB_PASSWORD") 
        driver   = '{ODBC Driver 18 for SQL Server}'

        print(server)
        print(database)
        print(username)
        print(db_password)

        # 2. Create the Connection String
        params = urllib.parse.quote_plus(
            f'DRIVER={driver};'
            f'SERVER={server};'
            f'DATABASE={database};'
            f'UID={username};'
            f'PWD={db_password};'
            f'Encrypt=yes;'
            f'TrustServerCertificate=no;'
        )

        # 3. Create the SQLAlchemy Engine
        conn_str = f"mssql+pyodbc:///?odbc_connect={params}"
        engine = create_engine(conn_str)

        query = "SELECT * FROM tbl_InflationAdjustedPrices_gold_Snapshot"
        
        # 4. Connect and Fetch Data
        with engine.connect() as conn:
            cursor = conn.connection.cursor()
            cursor.arraysize = 15000  # Optimized for speed
            
            cursor.execute(query)
            rows = cursor.fetchall()
            
            df = pd.DataFrame.from_records(rows, columns=[column[0] for column in cursor.description])
            return df
        
    except Exception as e:
        print(f"Error connecting to database: {e}")
        return None

# Execute for local testing
if __name__ == '__main__':
    df_final = get_azure_sql_data()
    if df_final is not None:
        print(df_final.head())
    else:
        print('A problem occurred while fetching the data. Please check the database connection.')

