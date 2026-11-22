# Data Analytics & Data Science Portfolio

Welcome! I am a Data professional transitioning into Data Analytics & Data Science. On this page you find my technical projects, focusing on data processing, data analytics, machine learning and intelligent document processing.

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

**Tech Stack:** Python | Docker | Terraform | Azure Container Apps | Open-Meteo API

In this project, I created a cloud-based web application where the user can download 3 different types of weather forecast reports (daily, hourly and combined) for a given location.

- **The Goal:** 
To automate the transformation of raw meteorological data into usable weather reports. By using the German ICON global model via the Open-Meteo API, this tool provides users with insights through a combination of daily, hourly or combined weather forecast reports, all compiled into shareable PDFs.

- **Key Features:** 
    - Automated retrieval of real-time weather forecast data using the Open-Meteo API.
    - Transformation of time-series data into a 7-day table and hourly weather graphs.
    - Generation of a structured PDF report featuring three distinct views: Daily, Hourly, and a Combined overview.
    - The use of **Github Actions** as a CI/CD engine.
    - Containerized with **Docker** and hosted as a Streamlit application within an **Azure Container App**.
    - Managed via **Terraform (IaC)**.
    - The use of **GitHub Actions OIDC** to securely authenticate with Azure services.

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
    - The use of **GitHub Actions** as a CI/CD engine.
    - Containerized with **Docker** and hosted as a Streamlit application within an **Azure Container App**.
    - Managed via **Terraform (IaC)**.
    - The use of **GitHub Actions OIDC** to securely authenticate with Azure services.


View detailed documentation & code:
[US Electricity Price Analytics - An End-to-End Data Pipeline & Visualization Tool](./kaggle/)


### 4. Machine Learning - Vinho Verde: Predictive Analytics for Red Wine Quality

**Tech Stack:** Python | scikit-learn | Machine Learning | open-source data from Kaggle

In this project, I created a supervised machine learning model to predict the quality of red wine based on physiochemical properties.

The following data source was used for this project: 

[P. Cortez, A. Cerdeira, F. Almeida, T. Matos and J. Reis. Modeling wine preferences by data mining from physiochemical properties. In Decision Support Systems, Elsevier, 47(4):547-553, 2009.](https://www.kaggle.com/datasets/uciml/red-wine-quality-cortez-et-al-2009)


- **The Goal:** 
    To create a machine learning model that can successfully identify wines labeled as 'bad'. From a business point of view, it is critical to identify these batches to preserve the brand quality associated with 'good' wines. 

- **Key Features:** 
    - Explore the wine dataset using **Unsupervised Machine Learning Techniques**.
    - Create a pipeline class that contains a **Supervised Machine Learning Model**.
    - Use the **AUC** value as a primary metric for model selection.
    - Perform **HyperParameter Tuning** to optimize model performance.
    - Evaluation through a **Classification Report** (Precision, Recall and F1-score).

View detailed documentation & code:
[Machine Learning - Vinho Verde: Predictive Analytics for Red Wine Quality](./machine_learning/)



### 5. Intelligent Document Processor

**Tech Stack:** Python | LangChain | Docker | Terraform | Azure AI Document Intelligence | Azure OpenAI | Azure Container Apps

This project contains an Intelligent Document Processing web application deployed on Azure. It is designed to automate the extraction of candidate personalia data and contact details from multi-format CVs (`.pdf`, `.png`, `.jpg`)
into a standardized Excel or CSV file.


- **The Goal:** To eliminate repetitive manual data entry for an HR department. Processing applicant personal details across disparate resume formats is labor-intensive and prone to human error.
This solution provides an automated workflow.

- **Key Features:**
    - Extraction of text data from pdf-files and images through **Azure OCR service**.
    - Retrieval of key data from the Azure OCR service's output via **Azure OpenAI service**.
    - Automatic generation of an Excel or CSV file containing a standardized overview of key data ready for further analysis or storage.
    - The use of **GitHub Actions** as a CI/CD engine.
    - Containerized with **Docker** and hosted as a Streamlit application within an **Azure Container App**.
    - Managed via **Terraform (IaC)**.
    - The use of **GitHub Actions OIDC** to securely authenticate with Azure services.

View detailed documentation & code:
[Intelligent Document Processor](./intelligent_document_processing/)



## Road Map

- [x] Launch Bigquery - Global Warming Trend Analyzer

- [x] Launch Meteo Data Pipeline - Automated Weather Forecast Reporting Tool

- [x] Launch US Electricity Price Analytics - An End-to-End Data Pipeline & Visualization Tool

- [x] Launch Machine Learning - Vinho Verde: Predictive Analytics for Red Wine Quality

- [x] Launch Intelligent Document Processor



## Connect with Me

- **Linkedin:** Jeroen Schotmans
 

