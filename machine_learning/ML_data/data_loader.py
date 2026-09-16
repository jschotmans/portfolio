from pathlib import Path
import numpy as np
import pandas as pd

class DataPreparation:
    def __init__(self):
        pass


    def __load_red_wine_data(self) -> pd.DataFrame:
        dataset_path = Path(__file__).resolve().parent.parent / "input_data" / "winequality-red.csv"
        raw_dataset = pd.read_csv(dataset_path)
        return raw_dataset


    def __remove_duplicate_rows(self, df: pd.DataFrame) -> pd.DataFrame:
        deduplicated_dataset = df.drop_duplicates().reset_index(drop=True)
        return deduplicated_dataset


    def __fix_density_scale(self, df: pd.DataFrame, 
                            column: str = "density") -> pd.DataFrame:
        fixed_df = df.copy()
        density = fixed_df[column]

        # Fix values like 10.x -> 1.0x and 100.x -> 1.00x
        fixed_df.loc[(density >= 10) & (density < 100), column] = (
            density[(density >= 10) & (density < 100)] / 10
        )
        fixed_df.loc[(density >= 100) & (density < 1000), column] = (
            density[(density >= 100) & (density < 1000)] / 100
        )

        return fixed_df


    def __classify_quality(self, quality_scores: np.ndarray) -> np.ndarray:
        quality_labels = np.select(
            [quality_scores < 6], #smaller than 6, labeled as bad wine
            ["bad"],
            default="good",
        )
        return quality_labels


    def red_wine_data(self) -> dict[str, np.ndarray | str]:

        try: 
            wine_df = self.__fix_density_scale(self.__remove_duplicate_rows(self.__load_red_wine_data()))
            quality_scores = wine_df["quality"].to_numpy()
            quality = self.__classify_quality(quality_scores)
            feature_names = wine_df.drop(columns=["quality"]).columns.to_numpy()
            data = wine_df.drop(columns=["quality"]).to_numpy()

            red_wine_dataset = {
                "data": data,
                "target": quality,
                "target_scores": quality_scores,
                "target_names": np.array(["bad", "good"]),
                "feature_names": feature_names,
                "DESCR": 
                """
                Red Wine Quality
                Content
                For more information, read [Cortez et al., 2009].

                Input variables (based on physicochemical tests):

                1 - fixed acidity
                2 - volatile acidity
                3 - citric acid
                4 - residual sugar
                5 - chlorides
                6 - free sulfur dioxide
                7 - total sulfur dioxide
                8 - density
                9 - pH
                10 - sulphates
                11 - alcohol
                Output variable (based on sensory data):
                12 - quality (grouped as low, medium, high)

                Inspiration
                Use machine learning to determine which physiochemical properties make a wine 'good'!
                Acknowledgements
                This dataset is also available from the UCI machine learning repository, https://archive.ics.uci.edu/ml/datasets/wine+quality , I just shared it to kaggle for convenience. (I am mistaken and the public license type disallowed me from doing so, I will take this down at first request. I am not the owner of this dataset.
                Please include this citation if you plan to use this database: P. Cortez, A. Cerdeira, F. Almeida, T. Matos and J. Reis. Modeling wine preferences by data mining from physicochemical properties. In Decision Support Systems, Elsevier, 47(4):547-553, 2009.
                Relevant publication
                P. Cortez, A. Cerdeira, F. Almeida, T. Matos and J. Reis. Modeling wine preferences by data mining from physicochemical properties.
                In Decision Support Systems, Elsevier, 47(4):547-553, 2009.
                """,
                "file_name": "winequality-red.csv",
            }

            return red_wine_dataset

        except Exception as e:
            raise Exception(f"An error occured during data loading: {e}.")




if __name__ == '__main__':

    data_loader = DataPreparation()
    wine_dataset = data_loader.red_wine_data()

    print(wine_dataset.keys())