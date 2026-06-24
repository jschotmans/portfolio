import pytest
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt 
from kaggle.kaggle_data.electricity_price_analyzer import ElectricityPriceAnalyzer 


@pytest.fixture
def sample_data():
    """Creates a valid dataframe for 50 states across two years."""
    states = [f"State_{i}" for i in range(50)]
    
    # Data for 2009
    df_2009 = pd.DataFrame({
        'stateDescription': states,
        'sectorName': ['residential'] * 50,
        'year': [2009] * 50,
        'avg_real_price_per_kwh': np.random.uniform(10, 20, 50)
    })
    
    # Data for 2023 (The max year)
    df_2023 = pd.DataFrame({
        'stateDescription': states,
        'sectorName': ['residential'] * 50,
        'year': [2023] * 50,
        'avg_real_price_per_kwh': np.random.uniform(12, 25, 50)
    })
    
    return pd.concat([df_2009, df_2023], ignore_index=True)


def test_state_ranking_returns_barchart_object(sample_data):
    """
    Test that the method returns a Matplotlib Figure object.
    """
    analyzer = ElectricityPriceAnalyzer(sql_df=sample_data)
    
    # 1. Execute the method
    result = analyzer.state_ranking(chosen_year= 2009, chosen_sector='residential')
    
    # 2. Check that it didn't return None
    assert result is not None, "The method returned None. Check for errors in plotting logic."
    
    # 3. Verify it is a Matplotlib Figure
    # We check for the 'savefig' method because that's what your processor needs.
    assert isinstance(result, plt.Figure), "The returned object is not a Matplotlib Figure."
    assert hasattr(result, 'savefig'), "The returned object does not have a savefig method."

def test_returned_barchart_can_be_saved(sample_data, tmp_path):
    """
    Test that the object returned can actually be saved to a file.
    """
    analyzer = ElectricityPriceAnalyzer(sql_df=sample_data)
    result = analyzer.state_ranking(chosen_year = 2009, chosen_sector='residential')
    
    # Create a temporary path for the file
    test_file = tmp_path / "test_output_state_ranking_barchart.pdf"
    
    # Save the returned object
    result.savefig(test_file)
    
    # Verify the file exists and is not empty
    assert test_file.exists()
    assert test_file.stat().st_size > 0