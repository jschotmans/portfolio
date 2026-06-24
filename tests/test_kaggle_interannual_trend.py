import pytest
import pandas as pd
from kaggle.kaggle_data.electricity_price_analyzer import ElectricityPriceAnalyzer 


@pytest.fixture
def sample_data():
    """Creates a fake dataframe for testing."""
    data = {
        'stateDescription': ['California', 'California', 'Texas', 'Texas'],
        'sectorName': ['residential', 'industrial', 'residential', 'industrial'],
        'year': [2021, 2022, 2021, 2022],
        'avg_nominal_price_per_kwh': [0.20, 0.22, 0.10, 0.11],
        'avg_real_price_per_kwh': [0.18, 0.19, 0.09, 0.10]
    }
    return pd.DataFrame(data)

def test_interannual_trend_returns_graph_object(sample_data):
    """
    Test that the method returns a Seaborn FacetGrid object
    instead of saving it internally.
    """
    analyzer = ElectricityPriceAnalyzer(sql_df=sample_data)
    
    # 1. Execute the method
    result = analyzer.interannual_trend(chosen_state="California")
    
    # 2. Check that it didn't return None (which happens if the try/except fails)
    assert result is not None, "The method returned None. Check for errors in plotting logic."
    
    # 3. Verify it is a graph object (Seaborn FacetGrid has a 'fig' attribute)
    assert hasattr(result, 'fig'), "The returned object is not a Seaborn FacetGrid."

def test_returned_graph_can_be_saved(sample_data, tmp_path):
    """
    Test that the object returned can actually be saved to a file 
    (Simulating what the processor file does).
    """
    analyzer = ElectricityPriceAnalyzer(sql_df=sample_data)
    result = analyzer.interannual_trend(chosen_state="California")
    
    # Create a temporary path for the file
    test_file = tmp_path / "test_output_interannual_graph.pdf"
    
    # Save the returned object
    result.savefig(test_file)
    
    # Verify the file exists and is not empty
    assert test_file.exists()
    assert test_file.stat().st_size > 0