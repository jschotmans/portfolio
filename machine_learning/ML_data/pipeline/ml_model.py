#Import classes, functions and packages

from pathlib import Path
from sklearn.preprocessing import StandardScaler
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.model_selection import GridSearchCV
from sklearn.model_selection import cross_val_predict
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import precision_recall_curve
from sklearn.metrics import classification_report
from sklearn.metrics import make_scorer
from sklearn.metrics import precision_score
from sklearn.metrics import recall_score
from sklearn.metrics import average_precision_score
from sklearn.metrics import roc_auc_score
from sklearn.metrics import auc
from machine_learning.ml_data.data_loader import DataPreparation
import numpy as np
import matplotlib.pyplot as plt




class ModelBuilder:
    def __init__(self):
        self.data_injection = DataPreparation()
        self.wine_dataset = self.data_injection.red_wine_data()
        self._phase_cache = {}
        self.n_features = self.wine_dataset['data'].shape[1]
        self.feature_names = self.wine_dataset['feature_names']


    def __phase0_train_test_split_data(self):
        """PHASE 0: TRAIN-TEST-SPLIT AND SCALE FEATURES"""

        if "phase0" in self._phase_cache:
            return self._phase_cache["phase0"]

        # Split the data into a training set and test set
        X_train, X_test, y_train, y_test = train_test_split(self.wine_dataset['data'],
                                                                self.wine_dataset['target'],
                                                                stratify= self.wine_dataset['target'],
                                                                random_state=42
                                                                )

        # Scale the features
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)

        # Encode labels for ROC-AUC calculation
        le = LabelEncoder()
        y_test_encoded = le.fit_transform(y_test)

        ## Create a temporary binary target where 'bad' is 1 and 'good' is 0
        y_train_binary_bad = (y_train == 'bad').astype(int)


        phase0_data = {"X_test": X_test,
                       "y_train": y_train,
                       "y_test": y_test,
                       "X_train_scaled": X_train_scaled,
                       "X_test_scaled": X_test_scaled,
                       "y_test_encoded": y_test_encoded,
                       "y_train_binary_bad": y_train_binary_bad}
        self._phase_cache["phase0"] = phase0_data
        return phase0_data


    def phase1_model_selection(self):
        """PHASE 1: MODEL SELECTION USING ROC-AUC"""

        if "phase1" in self._phase_cache:
            return self._phase_cache["phase1"]

        #Load necessary variables
        dict_data = self.__phase0_train_test_split_data()
        X_train_scaled = dict_data["X_train_scaled"]
        y_train = dict_data["y_train"]
        y_train_binary_bad = dict_data["y_train_binary_bad"]


        base_models = {
            "Random Forest": RandomForestClassifier(class_weight= 'balanced', 
                                                    random_state=42, 
                                                    n_estimators=100),
            "Gradient Boosting": GradientBoostingClassifier(random_state=42, 
                                                            n_estimators=100)
        }

        roc_auc_scores = {}
        bad_indices = {}
        print(f"\n{'Model':<20} | {'ROC-AUC Score':<20}")
        print("-" * 45)

        for name, model in base_models.items():
            # Get probability predictions for ROC-AUC
            y_proba = cross_val_predict(model, X_train_scaled, y_train, cv=5, method='predict_proba')

            # Get the index of 'bad' class
            model_fitted = model.fit(X_train_scaled, y_train)
            bad_index = np.where(model_fitted.classes_ == 'bad')[0][0]
            bad_indices[name] = bad_index
            y_proba_bad = y_proba[:, bad_index]

            # Calculate ROC-AUC on cross-validation predictions
            roc_auc = roc_auc_score(y_train_binary_bad, y_proba_bad) 
            roc_auc_scores[name] = roc_auc
            print(f"{name:<20} | {roc_auc:.4f}")

        # Select best model
        best_model_name = max(roc_auc_scores, key=roc_auc_scores.get)
        best_roc_auc = roc_auc_scores[best_model_name]
        print(f"\n✓ Selected Model: {best_model_name} (ROC-AUC: {best_roc_auc:.4f})")

        phase1_data = {"base_models": base_models,
                       "best_model_name": best_model_name,
                       "bad_index": bad_indices[best_model_name]}
        self._phase_cache["phase1"] = phase1_data
        return phase1_data

    def phase2_hyperparameter_tuning(self):
        """PHASE 2: HYPERPARAMETER TUNING"""

        if "phase2" in self._phase_cache:
            return self._phase_cache["phase2"]

        #Load necessary variables
        dict_data = self.__phase0_train_test_split_data()
        X_train_scaled = dict_data["X_train_scaled"]
        y_train = dict_data["y_train"]

        dict_models = self.phase1_model_selection()
        base_models = dict_models["base_models"]
        best_model_name = dict_models["best_model_name"]


        # Define parameter grids for the selected model
        param_grids = {
            "Random Forest": {
                'n_estimators': [100, 200, 300],
                'max_depth': [10, 15, 20, None],
                'min_samples_split': [2, 5, 10],
                'min_samples_leaf': [1, 2, 4]
            },
            "Gradient Boosting": {
                'n_estimators': [300, 400, 500],
                'learning_rate': [0.01, 0.05, 0.1],
                'max_depth': [2, 3, 4],
                'subsample': [0.8, 0.9, 1.0]
            }
        }

        scorer = make_scorer(average_precision_score, response_method='predict_proba', pos_label='bad')

        print(f"\nTuning {best_model_name}...")
        base_model = base_models[best_model_name]

        grid_search = GridSearchCV(
            base_model,
            param_grids[best_model_name],
            cv=5,
            scoring=scorer,
            n_jobs=-1,
            verbose=1
        )

        grid_search.fit(X_train_scaled, y_train)
        best_model = grid_search.best_estimator_

        print(f"\n✓ Best Parameters Found:")
        for param, value in grid_search.best_params_.items():
            print(f"  {param}: {value}")
        print(f"  Best CV Mean Average Precision: {grid_search.best_score_:.4f}")

        phase2_data = {"best_model": best_model}
        self._phase_cache["phase2"] = phase2_data
        return phase2_data


    def phase3_precision_recall_curve(self):
        """PHASE 3: PRECISION-RECALL CURVE"""

        if "phase3" in self._phase_cache:
            return self._phase_cache["phase3"]

        #Load necessary variables
        dict_data = self.__phase0_train_test_split_data()
        X_train_scaled = dict_data["X_train_scaled"]
        y_train = dict_data["y_train"]
        y_train_binary_bad = dict_data["y_train_binary_bad"]

        dict_best_model = self.phase2_hyperparameter_tuning()
        best_model = dict_best_model["best_model"]


        # Get probability predictions using cross-validation on training data
        y_proba_cv = cross_val_predict(best_model, X_train_scaled, y_train, cv=5, method='predict_proba')
        bad_index = np.where(best_model.classes_ == 'bad')[0][0]
        y_proba_bad_cv = y_proba_cv[:, bad_index]

        # Calculate precision-recall curve on CV predictions
        precision_cv, recall_cv, thresholds_cv = precision_recall_curve(y_train_binary_bad, y_proba_bad_cv, pos_label=1) #y_train_encoded changed into y_train_binary_bad
        pr_auc = auc(recall_cv, precision_cv)

        print(f"\nPrecision-Recall AUC (on CV predictions): {pr_auc:.4f}")
        print(f"\nThreshold Analysis (on Cross-Validation Data):")
        print(f"{'Threshold':<15} | {'Precision':<15} | {'Recall':<15}")
        print("-" * 50)

        # Show thresholds at key points
        for i in [0, len(thresholds_cv)//4, len(thresholds_cv)//2, 3*len(thresholds_cv)//4, -1]:
            if i < len(thresholds_cv):
                thresh = thresholds_cv[i]
                prec = precision_cv[i]
                rec = recall_cv[i]
                print(f"{thresh:<15.3f} | {prec:<15.4f} | {rec:<15.4f}")


        phase3_data = {"thresholds_cv": thresholds_cv,
                       "precision_cv": precision_cv,
                       "recall_cv": recall_cv}
        self._phase_cache["phase3"] = phase3_data
        return phase3_data
    

    def phase4_find_optimal_threshold(self):
        """FIND OPTIMAL THRESHOLD ON VALIDATION DATA"""

        if "phase4" in self._phase_cache:
            return self._phase_cache["phase4"]

        dict_thresholds = self.phase3_precision_recall_curve()
        thresholds_cv = dict_thresholds["thresholds_cv"]
        precision_cv = dict_thresholds["precision_cv"]
        recall_cv = dict_thresholds["recall_cv"]

        # Find threshold that matches your requirements (Recall ~80%, Precision 50-60%)
        target_recall = 0.80
        target_precision_min = 0.50
        target_precision_max = 0.60

        print(f"\n" + "=" * 80)
        print("Finding Optimal Threshold (on Validation Data):")
        print("=" * 80)
        print(f"\nTarget Recall: {target_recall:.0%}")
        print(f"Target Precision: {target_precision_min:.0%} - {target_precision_max:.0%}")

        best_threshold = None
        best_diff = float('inf')

        for i, threshold in enumerate(thresholds_cv):
            prec = precision_cv[i]
            rec = recall_cv[i]

            # Check if this threshold meets criteria
            if (rec >= target_recall - 0.05) and (target_precision_min <= prec <= target_precision_max):
                if abs(rec - target_recall) < best_diff:
                    best_threshold = threshold
                    best_diff = abs(rec - target_recall)
                    best_prec_cv = prec
                    best_rec_cv = rec

        if best_threshold is None:
            # If no exact match, find closest to target recall
            candidates = []
            for i, threshold in enumerate(thresholds_cv):
                prec = precision_cv[i]
                rec = recall_cv[i]
                candidates.append({'threshold': threshold, 'precision': prec, 'recall': rec})

            candidates = sorted(candidates, key=lambda x: abs(x['recall'] - target_recall))
            best_candidate = candidates[0]
            best_threshold = best_candidate['threshold']
            best_prec_cv = best_candidate['precision']
            best_rec_cv = best_candidate['recall']

            print(f"\n⚠ No exact match found. Using closest to target recall:")

        print(f"\n✓ Optimal Threshold: {best_threshold:.4f}")
        print(f"  Validation Precision: {best_prec_cv:.4f}")
        print(f"  Validation Recall: {best_rec_cv:.4f}")


        phase4_data = {"best_threshold": best_threshold,
                       "best_prec_cv": best_prec_cv,
                       "best_rec_cv": best_rec_cv}
        self._phase_cache["phase4"] = phase4_data
        return phase4_data


    def phase5_apply_threshold_to_test_set(self):
        """PHASE 5: APPLY THRESHOLD TO TEST SET"""

        if "phase5" in self._phase_cache:
            return self._phase_cache["phase5"]

        #Load necessary variables
        dict_data = self.__phase0_train_test_split_data()
        X_test_scaled = dict_data["X_test_scaled"]
        y_test_encoded = dict_data["y_test_encoded"]
        y_test = dict_data["y_test"]

        dict_models = self.phase1_model_selection()
        best_model_name = dict_models["best_model_name"]

        dict_best_model = self.phase2_hyperparameter_tuning()
        best_model = dict_best_model["best_model"]

        dict_best_thresholds = self.phase4_find_optimal_threshold()
        best_threshold = dict_best_thresholds["best_threshold"]
        best_prec_cv = dict_best_thresholds["best_prec_cv"]
        best_rec_cv = dict_best_thresholds["best_rec_cv"]


        # Get predictions and probabilities on test set
        y_pred = best_model.predict(X_test_scaled)
        y_pred_proba_test = best_model.predict_proba(X_test_scaled)
        bad_index = np.where(best_model.classes_ == 'bad')[0][0]
        y_proba_bad_test = y_pred_proba_test[:, bad_index]

        test_roc_auc_default = roc_auc_score(y_test_encoded, y_proba_bad_test)
        test_accuracy_default = best_model.score(X_test_scaled, y_test)

        print(f"\n{best_model_name} Results:")
        print(f"\n--- Default Threshold (0.5) ---")
        print(f"  Accuracy: {test_accuracy_default:.4f}")
        print(f"  ROC-AUC: {test_roc_auc_default:.4f}")
        print(f"\nClassification Report (Default Threshold = 0.5):")
        print(classification_report(y_test, y_pred))

        # Apply optimized threshold to test set
        y_pred_optimized_encoded = np.where(y_proba_bad_test >= best_threshold, 0, 1)
        y_pred_optimized_labels = np.where(y_pred_optimized_encoded == 0, 'bad', 'good')

        test_accuracy_opt = np.mean(y_pred_optimized_labels == y_test)

        # Calculate test metrics for optimized threshold
        test_prec_opt = precision_score(y_test_encoded, y_pred_optimized_encoded, pos_label=0, zero_division=0)
        test_rec_opt = recall_score(y_test_encoded, y_pred_optimized_encoded, pos_label=0, zero_division=0)

        print(f"\n--- Optimized Threshold ({best_threshold:.4f}) ---")
        print(f"  Test Accuracy: {test_accuracy_opt:.4f}")
        print(f"  Test Precision (bad class): {test_prec_opt:.4f}")
        print(f"  Test Recall (bad class): {test_rec_opt:.4f}")
        print(f"\nNote: Threshold optimized on validation data, applied to test set")
        print(f"Validation Precision: {best_prec_cv:.4f} | Validation Recall: {best_rec_cv:.4f}")
        print(f"Test Precision: {test_prec_opt:.4f} | Test Recall: {test_rec_opt:.4f}")

        print(f"\nClassification Report (Optimized Threshold = {best_threshold:.4f}):")
        print(classification_report(y_test, y_pred_optimized_labels))

        phase5_data = {"test_accuracy_default": test_accuracy_default,
                       "test_roc_auc_default": test_roc_auc_default,
                       "test_accuracy_opt": test_accuracy_opt,
                       "test_prec_opt": test_prec_opt,
                       "test_rec_opt": test_rec_opt,
                       "best_threshold": best_threshold}
        self._phase_cache["phase5"] = phase5_data
        return phase5_data


    def process(self):
        """RUN THE FULL MODEL BUILDING PIPELINE"""

        self.__phase0_train_test_split_data()
        self.phase1_model_selection()
        self.phase2_hyperparameter_tuning()
        self.phase3_precision_recall_curve()
        self.phase4_find_optimal_threshold()
        return self.phase5_apply_threshold_to_test_set()


    def plot_feature_importances(self):
        """PLOTTING FEATURE IMPORTANCES OF BEST MODEL"""
        phase1_data = self.phase1_model_selection()
        phase2_data = self.phase2_hyperparameter_tuning()

        best_model_name = phase1_data["best_model_name"]
        best_model = phase2_data["best_model"]

        output_dir = Path(__file__).resolve().parent.parent.parent / "output"
        output_dir.mkdir(parents=True, exist_ok=True)
        output_file = output_dir / f"{best_model_name}_feature_importances.pdf"

        plt.figure(figsize=(10, 6))
        plt.barh(range(self.n_features), best_model.feature_importances_, align='center')
        plt.yticks(np.arange(self.n_features), self.feature_names)
        plt.xlabel("Feature importance")
        plt.ylabel("Feature")
        plt.title(f'Feature Importances found by {best_model_name} model\n for wine dataset',  fontweight='bold')
        plt.savefig(output_file, format="pdf", bbox_inches="tight")
        plt.close()
        return output_file



if __name__ == '__main__':
    ml_model = ModelBuilder()
    ml_model.process()
    ml_model.plot_feature_importances()
