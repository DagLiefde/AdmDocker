import re

class PasswordValidationError(Exception):
    """Excepción lanzada cuando una contraseña no cumple las políticas de seguridad."""
    pass

def validate_password(password: str) -> bool:
    """
    Verifica que la contraseña cumpla con las políticas definidas:
    - No contener espacios en blanco.
    - Incluir al menos un carácter especial.
    - Incluir al menos una letra mayúscula.
    """
    if re.search(r'\s', password):
        raise PasswordValidationError("La contraseña no debe contener espacios en blanco.")
    
    if not any(char.isupper() for char in password):
        raise PasswordValidationError("La contraseña debe incluir al menos una letra mayúscula.")
        
    if not re.search(r'[^a-zA-Z0-9]', password):
        raise PasswordValidationError("La contraseña debe incluir al menos un carácter especial.")
        
    return True
