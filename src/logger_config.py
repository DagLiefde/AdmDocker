import logging
import os
from config_loader import config

def setup_logger():
    log_file = config.get('General', 'log_file', fallback='/var/log/user_manager.log')
    
    # Ensure log directory exists
    log_dir = os.path.dirname(log_file)
    if not os.path.exists(log_dir):
        try:
            os.makedirs(log_dir, exist_ok=True)
        except PermissionError:
            print(f"Warning: Cannot create log directory {log_dir}. Falling back to console logging only.")
            log_file = None

    logger = logging.getLogger("UserManager")
    logger.setLevel(logging.INFO)
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')

    # Console Handler
    ch = logging.StreamHandler()
    ch.setLevel(logging.INFO)
    ch.setFormatter(formatter)
    logger.addHandler(ch)

    # File Handler
    if log_file:
        try:
            fh = logging.FileHandler(log_file)
            fh.setLevel(logging.INFO)
            fh.setFormatter(formatter)
            logger.addHandler(fh)
        except PermissionError:
            print(f"Warning: Cannot write to log file {log_file}.")

    return logger

logger = setup_logger()
