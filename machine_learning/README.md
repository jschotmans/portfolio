# ML - Vinho Verde: Predictive Analytics for Red Wine Quality

## 1. DESCRIPTION

This project applies a machine learning workflow (scikit-learn package) to the Vinho Verde dataset to predict the quality of Portuguese red wine based on its physicochemical properties (e.g., acidity, pH, alcohol content).

The **primary objective** is to build a robust binary classifier that distinguishes "Bad" wines (quality score < 6) from "Good" wines, providing winemakers with insights into the chemical factors that drive premium ratings.


The project follows a structured end-to-end pipeline:

```mermaid
graph TD
    A[Cleaned Wine Dataset] --> B(1. EDA & PCA)
    B --> C(2. Target Engineering)
    C --> D(3. Model Selection & Optimization)
    D --> E(4. Final Evaluation)
    E --> F(5. Interpretability)

    style D fill:#f96,stroke:#333,stroke-width:2px
```


1. **Exploratory Data Analysis (EDA)**: Visualized feature distributions and applied Principal Component Analysis (PCA) to assess class separability and data variance.
   
2. **Target Engineering**: Converted the 10-point quality scale into a binary classification problem: "Bad" wine if quality score < 6, "Good" wine if quality score >= 6.
   
3. **Model Selection & Optimization**:
    * **Evaluation Metric**: Used AUC (Area Under the Curve) as the primary selection metric to ensure performance across both classes.
    * **Hyperparameter Tuning**: Implemented GridSearchCV() to fine-tune the selected model.
    * **Threshold Optimization**: Calculated precision-recall curves on CV predictions and identified the optimal threshold on the validation set to balance the trade-off between false positives and false negatives.

4. **Final Evaluation**: Applied the optimal threshold to the test set and used a Classification Report for final assessment.
   
5. **Interpretability**: Visualized Feature Importances to identify the chemical signatures of high vs. low-quality wine.




## 2. SETUP & CREDENTIALS

## 3. USAGE EXAMPLE

## 4. HOW IT WORKS


Explanation why result precision for bad class is 61% while max_target_precision is 60%

Thresholds are selected to prioritize recall (~80% target); when no threshold also meets the 50–60% precision band, a fallback picks the recall-closest threshold, so observed precision may sit slightly outside the target range.


## 5. LICENSE
Distributed under the MIT License.


## 6. CONTACT
Created by Jeroen Schotmans

GitHub: https://github.com/jschotmans/portfolio
