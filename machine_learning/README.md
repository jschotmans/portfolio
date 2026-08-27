# ML - Vinho Verde: Predictive Analytics for Red Wine Quality

## 1. DESCRIPTION

This project applies a machine learning workflow (scikit-learn package) to the Vinho Verde dataset to predict the quality of Portuguese red wine based on its physicochemical properties (e.g., acidity, pH, alcohol content).

The **primary objective** is to build a robust binary classifier that distinguishes "Bad" wines (quality score < 6) from "Good" wines, providing winemakers with insights into the chemical factors that drive premium ratings.

Following **business goals** are set for the application: 
* Recall value: 85%
* Minimum Precision value: 50%
* Maximum Precision value: 65%


The project follows a structured end-to-end pipeline:

```mermaid
graph TD
    A[Cleaned Wine Dataset] --> B(1. Target Engineering)
    B --> C(2. EDA & PCA)
    C --> D(3. ML Pipeline & Final Evaulation)
    D --> F(4. Interpretability)

    style D fill:#f96,stroke:#333,stroke-width:2px
```


1. **Target Engineering**: Converted the 10-point quality scale into a binary classification problem: "Bad" wine if quality score < 6, "Good" wine if quality score >= 6.

2. **Exploratory Data Analysis (EDA)**: Visualized feature distributions and applied Principal Component Analysis (PCA) to assess class separability and data variance.
   
3. **ML Pipeline & Final Evaulation**:
    * **Model Selection**: Used AUC-ROC as the primary selection metric to select an appropriate classifier (based on training set).
    * **Hyperparameter Tuning**: Implemented Pipeline() and GridSearchCV() to tune the selected model (based on training set).
    * **PR Curve Calculation**: Calculated precision-recall curve on CV predictions (based on training set). 
    * **Threshold Optimization**: Identified the optimal threshold on the validation set to balance the trade-off between false positives and false negatives (based on results from PR curve).
    * **Apply to Test Set**: Applied the optimal threshold to the test set and used a Classification Report for final assessment.
   
4. **Interpretability**: Visualized Feature Importances to identify the chemical signatures of high vs. low-quality wine.




## 2. SETUP & CREDENTIALS

## 3. USAGE EXAMPLE

## 4. HOW IT WORKS




## 5. LICENSE
Distributed under the MIT License.


## 6. CONTACT
Created by Jeroen Schotmans

GitHub: https://github.com/jschotmans/portfolio
