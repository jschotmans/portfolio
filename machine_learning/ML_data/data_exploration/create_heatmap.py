from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
from machine_learning.ml_data.data_loader import DataPreparation
import matplotlib.pyplot as plt
import os

def create_heatmap(inject_data = DataPreparation()):

     # Load the clean wine data
    wine_dataset = inject_data.red_wine_data()

     # Scale the features
    scaler = StandardScaler()
    scaler.fit(wine_dataset['data'])
    X_scaled = scaler.transform(wine_dataset['data'])

    # Keep the first two principal components of the data
    pca = PCA(n_components=2)
    # Fit PCA model to wine data
    pca.fit(X_scaled)

    # Create output directory if it doesn't exist
    # Get the directory where this script is located
    script_dir = os.path.dirname(os.path.abspath(__file__))
    output_dir = os.path.join(script_dir, "..", "..", "output")
    os.makedirs(output_dir, exist_ok=True)

    plt.matshow(pca.components_, cmap='cividis')
    plt.yticks([0, 1], ["First component", "Second component"])
    plt.colorbar()
    plt.xticks(range(len(wine_dataset['feature_names'])),
    wine_dataset['feature_names'], rotation=60, ha='left')
    plt.title("Heatmap of first two principal components\n on wine dataset", fontweight='bold')
    plt.xlabel("Feature")
    plt.ylabel("Principal components")
    plt.savefig(os.path.join(output_dir, "pca_heatmap.pdf"), format="pdf", bbox_inches="tight")



if __name__ == '__main__':
    create_heatmap()