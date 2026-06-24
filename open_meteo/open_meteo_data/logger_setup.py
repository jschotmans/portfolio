
import logging
from pathlib import Path

# Calculate the Project Root (the file is 2 levels deep: root/package/file.py)
PROJECT_ROOT = Path(__file__).resolve().parent.parent
LOG_FILE_PATH = PROJECT_ROOT / "open_meteo_application.log"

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

        # 2. Stream Handler (Prints to console)
        stream_handler = logging.StreamHandler()
        stream_formatter = logging.Formatter('%(levelname)s: %(message)s') # Simpler format for console
        stream_handler.setFormatter(stream_formatter)
        logger.addHandler(stream_handler)

    return logger