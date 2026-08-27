# ML - Vinho Verde: Predictive Analytics for Red Wine Quality

## 1. DESCRIPTION

This project applies a machine learning workflow (scikit-learn package) to the Vinho Verde dataset to predict the quality of Portuguese red wine based on its physicochemical properties (e.g., acidity, pH, alcohol content).

The **primary objective** is to build a robust binary classifier that distinguishes "Bad" wines (quality score < 6) from "Good" wines, providing winemakers with insights into the chemical factors that drive premium ratings.

The following **business goals** are set: 
* Minimum Recall Value: 85%
* Minimum Precision Value: 50%
* Maximum Precision Value: 65%


The project follows a structured end-to-end pipeline:

```mermaid
graph TD
    A[Cleaned Wine Dataset] --> B(1. Target Engineering)
    B --> C(2. EDA & PCA)
    C --> D(3. ML Pipeline & Final Evaluation)
    D --> F(4. Interpretability)

    style D fill:#f96,stroke:#333,stroke-width:2px
```


1. **Target Engineering**: Converted the 10-point quality scale into a binary classification problem: "Bad" wine if quality score < 6, "Good" wine if quality score >= 6.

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

The primary way to run the tool is via the main entry point:


```bash
python -m machine_learning.main_ml_pipeline
```

Below is an example of how to use the Ml pipeline in your own analysis:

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

The following steps are performed:

* Creation of a heatmap using PCA
* Create of a 2D scatter plot using PCA
* Execution of the machine learning pipeline
* Generation of a barchart containg feature importances for the chosen model

As a first step **Principal Component Analysis techniques** are used to explore the wine dataset.

The figure below shows a **scatter plot** of the first two principal components. 
It is clearly demonstrated that both classes have significant overlap. In this case it means that a linear model is not considered as an appropriate choice to distinguish samples classified as bad or good.

![machine_learning/example_output/pca_scatter_plot.png](example_output/pca_scatter_plot.png?raw=true)

The next figure illustrates a **heat map** using the first two principal components.

Folllowing observations can be made:

* Fixed acidity, citric acid and density are positively correlated along the *first principal component*, while volatile acidity and pH are negatively correlated along the same principal component.
* Free sulfur dioxide, total sulfur dioxide are positively correlated along the *second principal component*, while fixed acidity, citric acid and alcohol are negatively correlated along the same principal component.


![machine_learning/example_output/pca_heatmap.png](example_output/pca_heatmap.png?raw=true)


Based on these observations the machine learning pipeline provides two models to choose from:
* RandomForestClassifier
* GradientBoostingClassifier

The `MLPipeLine() class in pipeline.py` provides the possibility to plot **feature importances** of the selected model. 
The feature importances for Random Forest are shown below.


From the feature importances it can learned that alcohol is considered as important, but not whether a high alcohol percentage is indicative of a sample being classified as good or bad wine.


![machine_learning/example_output/RandomForest_feature_importances.png](example_output/RandomForest_feature_importances.png?raw=true)



## 4. HOW IT WORKS




![machine_learning/example_output/classification_report_optimized.png](example_output/classification_report_optimized.png?raw=true)


## 5. LICENSE
Distributed under the MIT License.


## 6. CONTACT
Created by Jeroen Schotmans

GitHub: https://github.com/jschotmans/portfolio
