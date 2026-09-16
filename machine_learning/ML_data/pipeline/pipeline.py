from pathlib import Path
from sklearn.preprocessing import StandardScaler
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.model_selection import GridSearchCV
from sklearn.model_selection import cross_val_predict
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline 
from sklearn.metrics import (precision_recall_curve, 
                             classification_report, 
                             make_scorer, 
                             average_precision_score,
                             roc_auc_score, auc
                             )
from machine_learning.ml_data.data_loader import DataPreparation
from machine_learning.ml_data.pipeline.classification_report_helper import save_classification_report
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd


class MLPipeLine:
    def __init__(self):
        self.data_injection = DataPreparation()
        self.wine_dataset = self.data_injection.red_wine_data()
        self._phase_cache = {}
        self.n_features = self.wine_dataset['data'].shape[1]
        self.feature_names = self.wine_dataset['feature_names']

    def __phase0_train_test_split_data(self):
        """PHASE 0: TRAIN-TEST-SPLIT (Scaling removed here)"""

        try:
            if "phase0" in self._phase_cache:
                return self._phase_cache["phase0"]

            X_train, X_test, y_train, y_test = train_test_split(
                self.wine_dataset['data'],
                self.wine_dataset['target'],
                stratify=self.wine_dataset['target'],
                random_state=42
            )

            # Encode labels for ROC-AUC calculation
            le = LabelEncoder()
            y_test_encoded = le.fit_transform(y_test)

            # Binary target for scoring
            y_train_binary_bad = (y_train == 'bad').astype(int)

            phase0_data = {
                "X_train": X_train,
                "X_test": X_test,
                "y_train": y_train,
                "y_test": y_test,
                "y_test_encoded": y_test_encoded,
                "y_train_binary_bad": y_train_binary_bad
            }
            self._phase_cache["phase0"] = phase0_data
            return phase0_data
        
        except Exception as e:
            raise Exception(f"An error occured in phase 0 of MLPipeline class: {e}.")

    def phase1_model_selection(self):
        """PHASE 1: MODEL SELECTION USING ROC-AUC"""

        try:
            if "phase1" in self._phase_cache:
                return self._phase_cache["phase1"]

            dict_data = self.__phase0_train_test_split_data()
            X_train = dict_data["X_train"]
            y_train = dict_data["y_train"]
            y_train_binary_bad = dict_data["y_train_binary_bad"]

            # Models wrapped in pipelines for fair comparison
            base_models = {
                "Random Forest": Pipeline([
                    ('scaler', StandardScaler()),
                    ('classifier', RandomForestClassifier(class_weight='balanced', random_state=42, n_estimators=100))
                ]),
                "Gradient Boosting": Pipeline([
                    ('scaler', StandardScaler()),
                    ('classifier', GradientBoostingClassifier(random_state=42, n_estimators=100))
                ])
            }

            roc_auc_scores = {}
            bad_indices = {}
            print(f"\n{'Model':<20} | {'ROC-AUC Score':<20}")
            print("-" * 45)

            for name, pipeline in base_models.items():
                y_proba = cross_val_predict(pipeline, X_train, y_train, cv=5, method='predict_proba')
                
                # Fit to get class mapping
                pipeline.fit(X_train, y_train)
                # Access the classifier step to find class index
                clf = pipeline.named_steps['classifier'] # Get the named step of the classifier
                bad_index = np.where(clf.classes_ == 'bad')[0][0]
                bad_indices[name] = bad_index
                
                y_proba_bad = y_proba[:, bad_index]
                roc_auc = roc_auc_score(y_train_binary_bad, y_proba_bad) 
                roc_auc_scores[name] = roc_auc
                print(f"{name:<20} | {roc_auc:.4f}")

            best_model_name = max(roc_auc_scores, key=roc_auc_scores.get)
            best_roc_auc = roc_auc_scores[best_model_name]
            print(f"\n✓ Selected Model: {best_model_name} (ROC-AUC: {best_roc_auc:.4f})")

            phase1_data = {
                "base_models": base_models,
                "best_model_name": best_model_name,
                "bad_index": bad_indices[best_model_name]
            }
            self._phase_cache["phase1"] = phase1_data
            return phase1_data

        except Exception as e:
            raise Exception(f"An error occured in phase 1 of MLPipeline class: {e}.")

    def phase2_hyperparameter_tuning(self):
        """PHASE 2: HYPERPARAMETER TUNING USING PIPELINE"""

        try:
            if "phase2" in self._phase_cache:
                return self._phase_cache["phase2"]

            dict_data = self.__phase0_train_test_split_data()
            X_train = dict_data["X_train"]
            y_train = dict_data["y_train"]

            dict_models = self.phase1_model_selection()
            best_model_name = dict_models["best_model_name"]

            # Param grids adjusted for Pipeline (classifier__ prefix)
            param_grids = {
                "Random Forest": {
                    'classifier__n_estimators': [100, 200, 300],
                    'classifier__max_depth': [10, 15, 20, None],
                    'classifier__min_samples_split': [2, 5, 10],
                    'classifier__min_samples_leaf': [1, 2, 4]
                },
                "Gradient Boosting": {
                    'classifier__n_estimators': [300, 400, 500],
                    'classifier__learning_rate': [0.01, 0.05, 0.1],
                    'classifier__max_depth': [2, 3, 4],
                    'classifier__subsample': [0.8, 0.9, 1.0]
                }
            }

            # The best_model from phase1 is already a Pipeline object
            pipeline = dict_models["base_models"][best_model_name]
            
            scorer = make_scorer(average_precision_score, response_method='predict_proba', pos_label='bad')

            print(f"\nTuning {best_model_name} Pipeline...")
            grid_search = GridSearchCV(
                pipeline,
                param_grids[best_model_name],
                cv=5,
                scoring=scorer,
                n_jobs=-1,
                verbose=1
            )

            grid_search.fit(X_train, y_train)
            best_pipeline = grid_search.best_estimator_

            print(f"\n✓ Best Parameters Found:")
            for param, value in grid_search.best_params_.items():
                print(f"  {param}: {value}")
            print(f"  Best CV Mean Average Precision: {grid_search.best_score_:.4f}")

            phase2_data = {"best_model": best_pipeline}
            self._phase_cache["phase2"] = phase2_data
            return phase2_data

        except Exception as e:
            raise Exception(f"An error occured in phase 2 of MLPipeline class: {e}.")

    def phase3_precision_recall_curve(self):
        """PHASE 3: PRECISION-RECALL CURVE"""

        try:
            if "phase3" in self._phase_cache:
                return self._phase_cache["phase3"]

            dict_data = self.__phase0_train_test_split_data()
            X_train = dict_data["X_train"]
            y_train_binary_bad = dict_data["y_train_binary_bad"]

            dict_best_model = self.phase2_hyperparameter_tuning()
            best_pipeline = dict_best_model["best_model"]

            # Pipeline handles scaling automatically during cross-validation
            y_proba_cv = cross_val_predict(best_pipeline, X_train, dict_data["y_train"], cv=5, method='predict_proba')
            
            # Access classifier step for classes
            clf = best_pipeline.named_steps['classifier']
            bad_index = np.where(clf.classes_ == 'bad')[0][0]
            y_proba_bad_cv = y_proba_cv[:, bad_index]

            precision_cv, recall_cv, thresholds_cv = precision_recall_curve(y_train_binary_bad, y_proba_bad_cv, pos_label=1)
            pr_auc = auc(recall_cv, precision_cv)

            print(f"\nPrecision-Recall AUC (on CV predictions): {pr_auc:.4f}")
            
            phase3_data = {"thresholds_cv": thresholds_cv, "precision_cv": precision_cv, "recall_cv": recall_cv}
            self._phase_cache["phase3"] = phase3_data
            return phase3_data

        except Exception as e:
            raise Exception(f"An error occured in phase 3 of MLPipeline class: {e}.")


    def phase4_find_optimal_threshold(self):
        """FIND OPTIMAL THRESHOLD ON VALIDATION DATA"""

        try:
            if "phase4" in self._phase_cache: 
                return self._phase_cache["phase4"]
            
            dict_thresholds = self.phase3_precision_recall_curve()
            thresholds_cv, precision_cv, recall_cv = dict_thresholds["thresholds_cv"], dict_thresholds["precision_cv"], dict_thresholds["recall_cv"]
            target_recall = 0.85
            target_precision_min = 0.50
            target_precision_max = 0.65
            
            best_threshold, best_diff = None, float('inf')
            for i, threshold in enumerate(thresholds_cv):
                prec, rec = precision_cv[i], recall_cv[i]
                if (rec >= target_recall - 0.05) and (target_precision_min <= prec <= target_precision_max):
                    if abs(rec - target_recall) < best_diff:
                        best_threshold, best_diff, best_prec_cv, best_rec_cv = threshold, abs(rec - target_recall), prec, rec

            if best_threshold is None:
                best_idx = np.argmin(np.abs(recall_cv - target_recall))
                best_threshold, best_prec_cv, best_rec_cv = thresholds_cv[best_idx], precision_cv[best_idx], recall_cv[best_idx]

            phase4_data = {"best_threshold": best_threshold, "best_prec_cv": best_prec_cv, "best_rec_cv": best_rec_cv}
            self._phase_cache["phase4"] = phase4_data
            return phase4_data

        except Exception as e:
            raise Exception(f"An error occured in phase 4 of MLPipeline class: {e}.")

    def phase5_apply_threshold_to_test_set(self):
        """PHASE 5: APPLY THRESHOLD TO TEST SET"""

        try:
            if "phase5" in self._phase_cache:
                return self._phase_cache["phase5"]

            dict_data = self.__phase0_train_test_split_data()
            X_test = dict_data["X_test"]
            y_test = dict_data["y_test"]

            phase1_data = self.phase1_model_selection()
            best_model_name = phase1_data["best_model_name"]

            dict_best_model = self.phase2_hyperparameter_tuning()
            best_pipeline = dict_best_model["best_model"]

            dict_best_thresholds = self.phase4_find_optimal_threshold()
            best_threshold = dict_best_thresholds["best_threshold"]

            # Pipeline handles scaling X_test automatically
            y_pred = best_pipeline.predict(X_test)
            y_pred_proba_test = best_pipeline.predict_proba(X_test)
            
            clf = best_pipeline.named_steps['classifier']
            bad_index = np.where(clf.classes_ == 'bad')[0][0]
            y_proba_bad_test = y_pred_proba_test[:, bad_index]

            print(f"\nClassification Report for {best_model_name} model\n (Default Threshold = 0.5):")
            print(classification_report(y_test, y_pred))

            y_pred_optimized_labels = np.where(y_proba_bad_test >= best_threshold, 'bad', 'good')

            print(f"\nClassification Report for {best_model_name} model\n (Optimized Threshold = {best_threshold:.4f}):")
            print(classification_report(y_test, y_pred_optimized_labels))


            # --- PDF GENERATION LOGIC ---
            # Define the two reports that need to be saved:

            reports_to_save = [
                {
                    "data": classification_report(y_test, y_pred, output_dict=True),
                    "title": f"Classification Report for {best_model_name} model\n (Default Threshold = 0.5)",
                    "filename": f"{best_model_name}_classification_report_default.pdf"
                },
                {
                    "data": classification_report(y_test, y_pred_optimized_labels, output_dict=True),
                    "title": f"Classification Report for {best_model_name} model\n (Optimized Threshold = {best_threshold:.4f})",
                    "filename": f"{best_model_name}_classification_report_optimized.pdf"
                }
            ]

            # Helper function to save classification reports
            save_classification_report(reports_to_save= reports_to_save)

            return {"best_threshold": best_threshold}

        except Exception as e:
            raise Exception(f"An error occured in phase 5 of MLPipeline class: {e}.")

    def plot_feature_importances(self):
        """PLOTTING FEATURE IMPORTANCES OF BEST MODEL"""

        try: 
            phase1_data = self.phase1_model_selection()
            phase2_data = self.phase2_hyperparameter_tuning()

            best_model_name = phase1_data["best_model_name"]
            best_pipeline = phase2_data["best_model"]
            
            # Access the classifier step from the pipeline
            clf = best_pipeline.named_steps['classifier']

            output_dir = Path(__file__).resolve().parent.parent.parent / "output"
            output_dir.mkdir(parents=True, exist_ok=True)
            output_file = output_dir / f"{best_model_name}_feature_importances.pdf"

            plt.figure(figsize=(10, 6))
            plt.barh(range(self.n_features), clf.feature_importances_, align='center')
            plt.yticks(np.arange(self.n_features), self.feature_names)
            plt.xlabel("Feature importance")
            plt.title(f'Feature Importances found by {best_model_name} model\n for wine dataset',  fontweight='bold')
            plt.savefig(output_file, format="pdf", bbox_inches="tight")
            plt.close()
            return output_file

        except Exception as e:
            raise Exception(f"An error occured during the plotting of feature importances: {e}.")

    def process(self):
        self.__phase0_train_test_split_data()
        self.phase1_model_selection()
        self.phase2_hyperparameter_tuning()
        self.phase3_precision_recall_curve()
        self.phase4_find_optimal_threshold()
        return self.phase5_apply_threshold_to_test_set()

if __name__ == '__main__':
    ml_model = MLPipeLine()
    ml_model.process()
    ml_model.plot_feature_importances()