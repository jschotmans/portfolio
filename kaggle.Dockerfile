# 1. Use Python 3.12 (Based on Debian 12 "Bookworm")
FROM python:3.12-slim

# 2. Set the working directory
WORKDIR /app

# 3. Install system dependencies & Microsoft ODBC Driver 18
# We combine these into ONE "RUN" to keep the image small.
# Note: Changed to debian/12 because python:3.12-slim is Debian 12.
RUN apt-get update && apt-get install -y \
    curl \
    gnupg2 \
    build-essential \
    && curl -fsSL https://packages.microsoft.com/keys/microsoft.asc | gpg --dearmor -o /usr/share/keyrings/microsoft-prod.gpg \
    && curl https://packages.microsoft.com/config/debian/12/prod.list > /etc/apt/sources.list.d/mssql-release.list \
    && apt-get update \
    && ACCEPT_EULA=Y apt-get install -y msodbcsql18 \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# 4. Copy requirements and install Python packages
COPY kaggle/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 5. Copy the rest of your code
COPY . .

# 6. Use port 80 for Azure
EXPOSE 80

# 7. Healthcheck (essential for Azure Container Apps)
HEALTHCHECK CMD curl --fail http://localhost:80/_stcore/health

# 8. Run the app
# IMPORTANT: Ensure "kaggle/name_app.py" matches your folder structure!
ENTRYPOINT ["streamlit", "run", "kaggle/main_kaggle_streamlit_app.py", "--server.port=80", "--server.address=0.0.0.0"]