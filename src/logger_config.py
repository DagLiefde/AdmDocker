import logging
import os
from config_loader import config

def setup_logger():
    """Configura el manejador de eventos y genera un archivo de registro."""
    log_file = config.get('General', 'log_file', fallback='/var/log/user_manager.log')
    
    # Evalúa y crea el directorio de registros si es necesario
    log_dir = os.path.dirname(log_file)
    if not os.path.exists(log_dir):
        try:
            os.makedirs(log_dir, exist_ok=True)
        except PermissionError:
            print(f"Advertencia: No se pudo crear el directorio de logs {log_dir}. Se usará la salida por consola únicamente.")
            log_file = None

    logger = logging.getLogger("UserManager")
    logger.setLevel(logging.INFO)
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')

    # Configuración de salida en consola
    ch = logging.StreamHandler()
    ch.setLevel(logging.INFO)
    ch.setFormatter(formatter)
    logger.addHandler(ch)

    # Configuración de salida en archivo
    if log_file:
        try:
            fh = logging.FileHandler(log_file)
            fh.setLevel(logging.INFO)
            fh.setFormatter(formatter)
            logger.addHandler(fh)
        except PermissionError:
            print(f"Advertencia: No se tienen permisos de escritura para el archivo {log_file}.")

    return logger

logger = setup_logger()
