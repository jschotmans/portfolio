# My portfolio: Cloud-Native Data engineering and Analytics

Welcome to my portfolio repository. On this page you find my technical projects, focusing on data processing, cloud analytics, and statistical modeling.

Each project link below redirects to its own detailed README.md with more elaborate technical explanations, setup instructions, and visualizations.



## Certifications

Microsoft : [Microsoft Certified: Azure Data Fundamentals](https://learn.microsoft.com/api/credentials/share/en-us/JeroenSchotmans-8478/50DD4AC0651E6A88?sharingId=D29D2885E44E4A52)

Microsoft : [Microsoft Certified: Azure Fundamentals](https://learn.microsoft.com/api/credentials/share/en-gb/JeroenSchotmans-8478/985533F0711CA0B?sharingId=D29D2885E44E4A52)

Python Institute : [PCAP™ – Certified Associate Python Programmer](https://verify.openedg.org/?id=q2CL.efEU.Abrw)

Python Institute : [PCEP™ – Certified Entry-Level Python Programmer](https://verify.openedg.org/?id=OMpz.mJPu.Zmkt)



## Projects Overview

### 1. Bigquery - Global Warming Analyzer

**Tech Stack:** Python | Google BigQuery | SQL

In this project, I bridge the gap between cloud data warehousing and statistical analysis.

- **The Goal:** 
Investigate whether specific locations show a statistically significant warming trend over time.

- **Key Features:** 
    - Automated SQL queries to BigQuery.
    - Time-series analysis and significance testing (p-values).
    - Dynamic location-based filtering.

View detailed documentation & code:
[Bigquery - Global Warming Analyzer](./bigquery/)

### 2. Meteo Data Pipeline - Automated Weather Forecast Reporting Tool

**Tech Stack:** Python | Docker | Azure Resource Manager | Azure Container Apps | Open-Meteo API

In this project, I created a cloud-based web application where the user can download 3 different types of weather forecast reports (daily, hourly and combined) for a given location.

- **The Goal:** 
To automate the transformation of raw meteorological data into usable weather reports. By using the German ICON global model via the Open-Meteo API, this tool provides users with insights through a combination of daily, hourly or combined weather forecast reports, all compiled into shareable PDFs.

- **Key Features:** 
    - Automated retrieval of real-time weather forecast data using the Open-Meteo API.
    - Transformation of time-series data into a 7-day table and hourly weather graphs.
    - Generation of a structured PDF report featuring three distinct views: Daily, Hourly, and a Combined overview.
    - The use of **Github Actions** as a CI/CD engine.
    - Containerized with **Docker** and hosted as a Streamlit application within an **Azure Container App**.
    - Managed via **Azure Resource Manager (ARM) template (IaC)**.

View detailed documentation & code:
[Meteo Data Pipeline - Automated Weather Forecast Reporting Tool](./open_meteo/)


### 3. US Electricity Price Analytics - An End-to-End Data Pipeline & Visualization Tool

**Tech Stack:** Python (incl. Pytest) | Docker | Terraform | Azure Container Apps | Azure SQL Database | Azure Key Vault 

This project features a cloud-native web application deployed on Azure, designed to analyze historical price trends across the United States from 2001 to 2023.

To ensure analytical accuracy, I integrated **two distinct data sources**:

- Primary Data: [US Electricity Price dataset](https://www.kaggle.com/datasets/alistairking/electricity-prices) (Kaggle).

- Economic Context: [Consumer Price Index (CPI)](https://fred.stlouisfed.org/series/CPIAUCSL) from FRED (Federal Reserve Bank of St. Louis). 

I calculated the **Real Prices (inflation-adjusted)** so electricity prices can be compared in a meaningful way.

- **The Goal:** 
To provide an interactive dashboard which allows the user to explore historical US Electricity price data across different states, sectors and years. The tool provides 3 different visual outputs: line graphs, heatmaps and barcharts.

- **Key Features:** 
    - Relational data hosted in an **Azure SQL Database** with SQL views.
    - The use of an **Azure Key Vault** to store SQL DB credentials.
    - Automatic generation of a PDF report featuring three distinct visual outputs: interannual trend, interseasonal trend and a state ranking.
    - The use of **Github Actions** as a CI/CD engine.
    - Containerized with **Docker** and hosted as a Streamlit application within an **Azure Container App**.
    - Managed via **Terraform (Iac)**.


View detailed documentation & code:
[US Electricity Price Analytics - An End-to-End Data Pipeline & Visualization Tool](./kaggle/)


### 4. Next project

**Tech Stack:** Python, ..

In this project, ...

- **The Goal:** 

- **Key Features:** 
    - ...
    - ...
    - ...

View detailed documentation & code:
[Next Project]()



## Road Map

- [x] Launch Bigquery - Global Warming Trend Analyzer

- [x] Launch Meteo Data Pipeline - Automated Weather Forecast Reporting Tool

- [x] Launch Azure-Native US Electricity Price Analytics - An End-to-End Data Pipeline & Visualization Tool

- [ ] Next project



## Connect with Me

- **Linkedin:** Jeroen Schotmans
 

