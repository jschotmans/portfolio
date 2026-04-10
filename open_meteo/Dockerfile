# Use Python 3.12
FROM python:3.12-slim

# Set the working directory
WORKDIR /app

# Install system dependencies (required for some python libs)
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    software-properties-common \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of your code
COPY . .

# Streamlit uses port 8501 by default
EXPOSE 8501

# Healthcheck to tell Azure the app is alive
HEALTHCHECK CMD curl --fail http://localhost:8501/_stcore/health

# Command to run the app
ENTRYPOINT ["streamlit", "run", "open_meteo/streamlit_app.py", "--server.port=8501", "--server.address=0.0.0.0"]