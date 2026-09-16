# Machine Learning - Vinho Verde: Predictive Analytics for Red Wine Quality

## 1. DESCRIPTION

### Business Objectives & Success Metrics

This project applies a machine learning workflow (scikit-learn package) to the Vinho Verde dataset to predict the quality of Portuguese red wine based on its physicochemical properties (e.g., acidity, pH, alcohol content).

The **primary objective** is to build a robust binary classifier that distinguishes "Bad" wines (quality score < 6) from "Good" wines, providing winemakers with insights into the chemical factors that drive premium ratings.

To ensure the project delivers measurable value, I have aligned the strategic business goals with specific technical performance indicators (KPIs).

#### Strategic Business Goals

* **Risk Mitigation (Brand Protection)**: The primary priority is "Sensitivity." In this project I must identify as many "bad" wines as possible before they reach the consumer to protect the client's premium brand label.

* **Operational Efficiency**: While brand protection is key, the solution must minimize the manual effort required for secondary quality checks by ensuring the model doesn't over-flag "good" wines unnecessarily.

#### Technical KPI Mapping

These business goals are translated into the following model constraints:

<table>
  <thead>
    <tr style="background-color: #b5b1b1;">
      <th style="text-align: left;">Business Goal</th>
      <th style="text-align: left;">Technical Metric</th>
      <th style="text-align: left;">Target Value</th>
      <th style="text-align: left;">Reasoning</th>
    </tr>
  </thead>
  <tbody>
    <tr style="background-color: #ffffff;">
      <td><b>High Sensitivity</b></td>
      <td>Minimum Recall</td>
      <td>> 85%</td>
      <td>Ensures that at least 8.5 out of 10 wine bottles labeled as 'bad' are successfully intercepted.</td>
    </tr>
    <tr style="background-color: #ffffff;">
      <td><b>Effort Optimization</b></td>
      <td>Minimum Precision</td>
      <td>> 50%</td>
      <td>Guarantees that at least half of the flagged wine bottles are actually 'bad' labeled wines.</td>
    </tr>
    <tr style="background-color: #ffffff;">
      <td><b>Strategic Trade-off</b></td>
      <td>Target Precision Cap</td>
      <td><b>~ 65%</b></td>
      <td>I acknowledge that pushing precision beyond 65% would likely force a drop in Recall. This "cap" represents the client's willingness to accept a ~35% false-positive rate to maintain high brand safety.</td>
    </tr>
  </tbody>
</table>



### Pipeline Structure

The project follows a structured end-to-end pipeline:

```mermaid
graph TD
    A[Raw Wine Dataset] --> B(1. Data Preparation)
    B --> C(2. EDA & PCA)
    C --> D(3. ML Pipeline & Final Evaluation)
    D --> E(4. Interpretability)

    style B fill:#f96,stroke:#333,stroke-width:2px
    style C fill:#f96,stroke:#333,stroke-width:2px
    style D fill:#f96,stroke:#333,stroke-width:2px
    style E fill:#23b809,stroke:#333,stroke-width:2px
```

1. **Data Preparation**: 
    * **Data Cleaning & Prepare Data Structure**: Removed duplicate samples, corrected density feature (scale 0-1) and prepared data structure.
    * **Target Engineering**: Converted the 10-point quality scale into a binary classification problem: "Bad" wine if quality score < 6, "Good" wine if quality score >= 6.

2. **Exploratory Data Analysis (EDA)**: Visualized feature distributions and applied Principal Component Analysis (PCA) to assess class separability and data variance.
   
3. **ML Pipeline & Final Evaluation**:
    * **Model Selection**: Used AUC-ROC as the primary selection metric to select an appropriate classifier (based on training set).
    * **Hyperparameter Tuning**: Implemented Pipeline() and GridSearchCV() to tune the selected model (based on training set).
    * **PR Curve Calculation**: Calculated precision-recall curve on CV predictions (based on training set). 
    * **Threshold Optimization**: Identified the optimal threshold on the validation set to balance the trade-off between false positives and false negatives (based on results from PR curve).
    * **Apply to Test Set**: Applied the optimal threshold to the test set and used a Classification Report for final assessment.
   
4. **Interpretability**: Visualized Feature Importances to identify which features are considered as most important to the selected model.



## 2. SETUP & CREDENTIALS


### Prerequisites

* Anaconda: This project is configured for use with the Anaconda distribution.
* Environment Management: Uses Conda for environment isolation.

### Step-by-Step Installation

Create the Virtual Environment:
```bash
conda create --name ml_env python=3.10 -y
```

Activate the Environment:
```bash
conda activate ml_env
```

Install Dependencies:
```bash
pip install -r machine_learning/requirements.txt
```


The full project structure is shown in the diagram below.

```text
machine_learning/
├── __pycache__/                  # Automatically generated Python bytecode (compiled files)
├── input_data/                   # Source directory for raw, immutable datasets
├── ml_data/                      # Core package for data processing and logic
│   ├── __pycache__/              # Compiled Python files for this sub-module
│   ├── data_exploration/         # Tools for Exploratory Data Analysis (EDA)
│   │   ├── __pycache__/          # Compiled Python files for this sub-module
│   │   ├── __init__.py           # Module initializer
│   │   ├── create_heatmap.py     # Script for generating correlation heatmaps (PCA)
│   │   └── create_scatter_plot.py # Script for visualizing feature relationships (PCA)
│   ├── pipeline/                 # Automated ML workflow definitions
│   │   ├── __pycache__/          # Compiled Python files for this sub-module
│   │   ├── classification_report_helper.py # Helper for PDF classification report generation
│   │   └── pipeline.py           # Core pipeline architecture and logic
│   └── data_loader.py            # Logic for data ingestion and cleaning
├── output/                       # Final results (exploratory analysis, graphs, reports)
├── main_ml_pipeline.py           # Main Entry point to execute the full workflow
├── README.md                     # High-level project documentation
└── requirements.txt              # Python package dependencies
```

## 3. USAGE EXAMPLE

The primary way to run the tool is via the main entry point from the root directory:


```bash
python -m machine_learning.main_ml_pipeline
```

Below is an example of how to use the ML pipeline in your own analysis:

```python
from machine_learning.ml_data.data_exploration.create_scatter_plot import create_2D_scatter_plot
from machine_learning.ml_data.data_exploration.create_heatmap import create_heatmap
from machine_learning.ml_data.pipeline.pipeline import MLPipeLine


if __name__ == '__main__':

    #Use unsupervised ML techniques to explore wine dataset
    create_heatmap()
    create_2D_scatter_plot()

    #Create a ML model pipeline and plot feature importances
    machine_learning_model = MLPipeLine()
    machine_learning_model.process()
    machine_learning_model.plot_feature_importances()
```

### Analysis Workflow

The pipeline performs the following steps:

1. **Exploratory Data Analysis (EDA)**: Generates a heatmap and 2D scatter plot using Principal Component Analysis (PCA).

2. **Model Training**: Executes the machine learning pipeline (including hyperparameter tuning and threshold optimization).

3. **Evaluation**: Generates PDF classification reports (precision, recall, f1-score) and a feature importance bar chart.


**PCA: Scatter Plot**

The figure below shows a **scatter plot** of the first two principal components. 
It is clearly demonstrated that both classes have significant overlap. In this case it means that a linear model is not considered as an appropriate choice to distinguish samples classified as bad or good.

![machine_learning/example_output/pca_scatter_plot.png](example_output/pca_scatter_plot.png?raw=true)

**PCA: Feature Heatmap**

* Fixed acidity, citric acid and density are positively correlated along the *first principal component*, while volatile acidity and pH are negatively correlated along the same principal component.
* Free sulfur dioxide, total sulfur dioxide are positively correlated along the *second principal component*, while fixed acidity, citric acid and alcohol are negatively correlated along the same principal component.


![machine_learning/example_output/pca_heatmap.png](example_output/pca_heatmap.png?raw=true)


Based on these observations the machine learning pipeline provides two models to choose from:
* RandomForestClassifier
* GradientBoostingClassifier

*A Note on Data Scaling*

*While Ensembles of Decision Trees do not require feature scaling, **StandardScaler** was applied as a preprocessing step in this pipeline for two reasons:*

* *PCA Compatibility: The Exploratory Data Analysis (EDA) phase utilizes Principal Component Analysis. PCA is highly sensitive to the scale of features.*
* *Low Computational Overhead: Given the low dimensionality of the wine dataset (11 features), the computational cost of scaling is negligible, making "best practice" consistency more valuable than the marginal gain in processing speed.*


**Feature Importances**

The feature importances for the **Gradient Boosting** model are shown below.

From the feature importances it can learned that alcohol is considered as important, but not whether a high alcohol percentage is indicative of a sample being classified as good or bad wine.


![machine_learning/example_output/GradientBoosting_feature_importances.png](example_output/GradientBoosting_feature_importances.png?raw=true)



## 4. HOW IT WORKS

### Technical Structure

- `input_data/`: Stores raw source datasets in their original format.
- `data_loader.py`: Contains the `DataPreparation class`, which responsible for cleaning raw data and transforming it into a structure compatible with Scikit-Learn.
- `data_exploration/`: Module containing custom functions for PCA-based visualization (create_heatmap, create_scatter_plot).
- `pipeline/:` 
    - `pipeline.py`: Contains the core logic for the ML workflow, including scaling, model selection, and threshold tuning.
    - `classification_report_helper.py`: A utility module that converts standard Scikit-Learn classification reports into  PDF files.
- `main_ml_pipeline.py`: Main Entry point to execute the full machine learning workflow.


### Model Performance & Strategic Decision Making

During the `phase1_model_selection` process in `pipeline.py`, the **Gradient Boosting** model was selected for its performance (**AUC-ROC = 0.8155**).

#### Business Goal: Brand Preservation
The **primary objective** of this project is to protect the client's high-quality brand image by ensuring "bad" wines do not reach the consumer. This requires a model that is highly sensitive.

**Key Metrics (Optimized Threshold):** (see figure below)
*   **Recall (Bad Class): 90%** – The model successfully identifies 90% of all wines labeled as 'bad'.
*   **Precision (Bad Class): 65%** – When the model flags a wine as "bad", it is correct 65% of the time.

#### The Strategic Trade-off
By prioritizing a high **Recall (90%)** for bad wines, the model naturally produces more "False Positives." In this scenario, approximately **43% of wines flagged as 'bad' are actually 'good'**. 

This is a **trade-off** the client has accepted: they would rather discard a portion of good wine (the cost of quality control) than risk a single bad bottle damaging their premium brand reputation.


![machine_learning/example_output/GradientBoosting_classification_report_optimized.png](example_output/GradientBoosting_classification_report_optimized.png?raw=true)


## 5. LICENSE
Distributed under the MIT License.


## 6. CONTACT
Created by Jeroen Schotmans

GitHub: https://github.com/jschotmans/portfolio
