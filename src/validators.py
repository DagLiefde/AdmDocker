import re

class PasswordValidationError(Exception):
    pass

def validate_password(password: str) -> bool:
    """
    Validates that a password meets the required complexity:
    - No whitespaces.
    - At least one special character.
    - At least one uppercase letter.
    """
    # Se utiliza regex para atrapar cualquier tipo de espacio en blanco (espacio, tab, newline)
    if re.search(r'\s', password):
        raise PasswordValidationError("Password cannot contain whitespace.")
    
    if not any(char.isupper() for char in password):
        raise PasswordValidationError("Password must contain at least one uppercase letter.")
        
    # Special character logic (basically anything that is not alphanumeric)
    if not re.search(r'[^a-zA-Z0-9]', password):
        raise PasswordValidationError("Password must contain at least one special character.")
        
    return True
