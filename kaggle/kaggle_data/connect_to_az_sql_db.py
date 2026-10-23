import os
import urllib

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine

# The azure.identity and azure.keyvault are removed since Terraform handles this now

# Function to load variables from .env if the file exists for local testing.
# In Azure, this line does nothing because .env is not there (part of .gitignore files),
# so it falls back on the Azure environment variables (Terraform).
load_dotenv()


def _build_database_error_message(error: Exception, *, server: str | None, database: str | None,
                                  username: str | None) -> str:
    """Return a clearer explanation for local Azure SQL connectivity failures."""
    message = str(error)

    missing_vars = [
        name for name, value in {
            "DB_SERVER": server,
            "DB_NAME": database,
            "DB_USER": username,
            "DB_PASSWORD": os.getenv("DB_PASSWORD"),
        }.items() if value in (None, "")
    ]
    if missing_vars:
        return (
            "Database configuration is incomplete. Missing environment variables: "
            f"{', '.join(missing_vars)}. "
            "Set them before running the app locally or deploy the app in Azure."
        )

    if "not allowed to access the server" in message or "firewall" in message.lower():
        return (
            "Azure SQL firewall is blocking this machine. The app is trying to connect to "
            f"{server}, but this local IP address is not in the database firewall rule. "
            "Add your public IP to the Azure SQL server firewall, or run the app from an "
            "Azure-hosted network."
        )

    if "Login failed" in message or "login" in message.lower():
        return (
            "The database credentials are rejected. Check DB_USER and DB_PASSWORD and confirm "
            f"that the SQL login is valid for server '{server}' and database '{database}'."
        )

    return f"Error connecting to database: {message}"


def get_azure_sql_data():
    try:
        # 1. Get credentials from Environment (Set by Terraform)
        # These are much faster than calling Key Vault at runtime
        server = os.getenv("DB_SERVER")
        database = os.getenv("DB_NAME")
        username = os.getenv("DB_USER")
        db_password = os.getenv("DB_PASSWORD")
        driver = "{ODBC Driver 18 for SQL Server}"

        missing_vars = [
            name for name, value in {
                "DB_SERVER": server,
                "DB_NAME": database,
                "DB_USER": username,
                "DB_PASSWORD": db_password,
            }.items() if value in (None, "")
        ]
        if missing_vars:
            raise RuntimeError(
                "Database configuration is incomplete. Missing environment variables: "
                f"{', '.join(missing_vars)}."
            )

        # 2. Create the Connection String
        params = urllib.parse.quote_plus(
            f"DRIVER={driver};"
            f"SERVER={server};"
            f"DATABASE={database};"
            f"UID={username};"
            f"PWD={db_password};"
            f"Encrypt=yes;"
            f"TrustServerCertificate=yes;"
            f"Connection Timeout=10;"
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
        raise ValueError(_build_database_error_message(e, server=os.getenv("DB_SERVER"),
                                                       database=os.getenv("DB_NAME"),
                                                       username=os.getenv("DB_USER"))) from e


# Execute for local testing
if __name__ == '__main__':
    df_final = get_azure_sql_data()
    if df_final is not None:
        print(df_final.head())
    else:
        print("A problem occurred while fetching the data. Please check the database connection.")



