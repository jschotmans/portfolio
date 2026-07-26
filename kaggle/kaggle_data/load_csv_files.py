import os
import pandas as pd

def load_csv_file(SCRIPT_DIR: str, 
                   file_name: str):
    # 2. Navigate to the CSV file
    # Go UP one level from the script folder to 'kaggle', then into 'input_data'
    csv_path = os.path.abspath(os.path.join(SCRIPT_DIR, '..', 'input_data', file_name))

    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"Could not find the CSV file {file_name}.")

    df = pd.read_csv(csv_path, encoding='utf-8')

    return df