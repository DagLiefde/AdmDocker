import configparser
import os

CONFIG_FILE = os.path.join(os.path.dirname(__file__), 'config.ini')

config = configparser.ConfigParser()
if os.path.exists(CONFIG_FILE):
    config.read(CONFIG_FILE)
else:
    # Fallback default values if file is missing
    config.add_section('General')
    config.set('General', 'default_password', 'Temporal123!')
    config.set('General', 'password_expiration_days', '30')
    config.set('General', 'warning_days', '10')
    config.set('General', 'log_file', '/var/log/user_manager.log')
