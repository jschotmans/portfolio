import yaml
import sys
from pathlib import Path
from typing import Dict, Any

# Calculate the Project Root (the file is 2 levels deep: root/package/file.py)
PROJECT_ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = PROJECT_ROOT / "config.yaml"

def load_config() -> Dict[str, Any]:
    """
    Loads the YAML config file from the project root.
    Returns: A dictionary containing the config settings.
    Exits the program if the file is not found.
    """
    try:
        with open(CONFIG_PATH, "r") as f:
            config = yaml.safe_load(f)
        return config
    
    except FileNotFoundError:
        # We use print/sys.exit here because logging might not be set up yet
        print(f"CRITICAL ERROR: Configuration file not found at: {CONFIG_PATH}")
        sys.exit(1)
    except yaml.YAMLError as e:
        print(f"CRITICAL ERROR: Error parsing YAML file: {e}")
        sys.exit(1)

def get_project_root() -> Path:
    """Helper to return the root path for use in main.py"""
    return PROJECT_ROOT