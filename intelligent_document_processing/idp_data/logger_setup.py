
import logging
from pathlib import Path

# Calculate the Project Root (the file is 2 levels deep: root/package/file.py)
PROJECT_ROOT = Path(__file__).resolve().parent.parent
LOG_FILE_PATH = PROJECT_ROOT / "idp_application.log"

def setup_logging() -> logging.Logger:
    """
    Configures the logging system to write to a file and the console.
    Returns: A configured Logger object.
    """
    # Create a custom logger
    logger = logging.getLogger()
    logger.setLevel(logging.INFO)

    # Avoid adding handlers multiple times if this function is called twice
    if not logger.handlers:
        # 1. File Handler (Saves to file)
        file_handler = logging.FileHandler(LOG_FILE_PATH)
        file_formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        file_handler.setFormatter(file_formatter)
        logger.addHandler(file_handler)


    return logger