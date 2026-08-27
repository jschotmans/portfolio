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