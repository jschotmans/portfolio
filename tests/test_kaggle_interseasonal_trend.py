import pytest
import pandas as pd
import matplotlib.pyplot as plt 
from kaggle.kaggle_data.electricity_price_analyzer import ElectricityPriceAnalyzer 

@pytest.fixture
def sample_data():
    """Creates a fake dataframe with a full year of data for a heatmap."""
    data = {
        'stateDescription': ['California'] * 12,
        'sectorName': ['residential'] * 12,
        'year': [2022] * 12,
        'month': ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 
                      'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
        'avg_nominal_price_per_kwh': [0.20, 0.21, 0.19, 0.22, 0.23, 0.25, 
                                      0.26, 0.24, 0.22, 0.21, 0.20, 0.21],
        'avg_real_price_per_kwh': [0.18, 0.19, 0.17, 0.20, 0.21, 0.23, 
                                    0.24, 0.22, 0.20, 0.19, 0.18, 0.19]
    }
    return pd.DataFrame(data)

def test_interseasonal_trend_returns_heatmap_object(sample_data):
    """
    Test that the method returns a Matplotlib Figure object.
    """
    analyzer = ElectricityPriceAnalyzer(sql_df=sample_data)
    
    # 1. Execute the method
    result = analyzer.interseasonal_trend(chosen_state="California", chosen_sector='residential')
    
    # 2. Check that it didn't return None
    assert result is not None, "The method returned None. Check for errors in plotting logic."
    
    # 3. Verify it is a Matplotlib Figure
    # We check for the 'savefig' method because that's what your processor needs.
    assert isinstance(result, plt.Figure), "The returned object is not a Matplotlib Figure."
    assert hasattr(result, 'savefig'), "The returned object does not have a savefig method."

def test_returned_heatmap_can_be_saved(sample_data, tmp_path):
    """
    Test that the object returned can actually be saved to a file.
    """
    analyzer = ElectricityPriceAnalyzer(sql_df=sample_data)
    result = analyzer.interseasonal_trend(chosen_state="California", chosen_sector='residential')
    
    # Create a temporary path for the file
    test_file = tmp_path / "test_output_interseasonal_heatmap.pdf"
    
    # Save the returned object
    result.savefig(test_file)
    
    # Verify the file exists and is not empty
    assert test_file.exists()
    assert test_file.stat().st_size > 0