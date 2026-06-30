# Use Python 3.12
FROM python:3.12-slim

# Set the working directory
WORKDIR /app

# Install ONLY curl (required for the healthcheck)
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install
COPY open_meteo/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of your code
COPY . .

# Use port 80
EXPOSE 80

# Healthcheck to tell Azure the app is alive
HEALTHCHECK CMD curl --fail http://localhost:80/_stcore/health

# Command to run the app
ENTRYPOINT ["streamlit", "run", "open_meteo/main_open_meteo_streamlit_app.py", "--server.port=80", "--server.address=0.0.0.0"]