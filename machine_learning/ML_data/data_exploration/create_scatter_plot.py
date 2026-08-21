from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
from machine_learning.ml_data.data_loader import DataPreparation
import matplotlib.pyplot as plt
import mglearn
import os


def create_2D_scatter_plot(inject_data = DataPreparation()):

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

    # Transform data onto the first two principal components
    X_pca = pca.transform(X_scaled)

    # Create output directory if it doesn't exist
    # Get the directory where this script is located
    script_dir = os.path.dirname(os.path.abspath(__file__))
    output_dir = os.path.join(script_dir, "..", "..", "output")
    os.makedirs(output_dir, exist_ok=True)

    plt.figure(figsize=(8, 8))
    mglearn.discrete_scatter(X_pca[:, 0], X_pca[:, 1], wine_dataset['target'])
    plt.legend(wine_dataset['target_names'], loc="best")
    plt.gca().set_aspect("equal")
    plt.title("Two dimensional scatter plot of wine dataset", fontweight='bold')
    plt.xlabel("First principal component")
    plt.ylabel("Second principal component")

    plt.savefig(os.path.join(output_dir, "pca_scatter_plot.pdf"), format="pdf", bbox_inches="tight")

    plt.close()



if __name__ == '__main__':
    create_2D_scatter_plot()








