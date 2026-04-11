import subprocess
import pwd
import os
from logger_config import logger
from config_loader import config
from validators import validate_password, PasswordValidationError

class CLIError(Exception):
    """Excepción general para operaciones de la interfaz de línea de comandos."""
    pass

class UserManager:
    def __init__(self):
        self._check_root()
        self.default_password = config.get('General', 'default_password')
        
        try:
            validate_password(self.default_password)
        except PasswordValidationError as e:
            logger.error(f"La contraseña predeterminada configurada no es válida: {e}")
            raise CLIError("Error en la configuración de la contraseña predeterminada.")

    def _check_root(self):
        """Bloquea la ejecución si el usuario actual no tiene privilegios de superusuario."""
        if os.geteuid() != 0:
            logger.error("Intento de ejecución sin privilegios de administrador.")
            raise CLIError("Este programa requiere permisos de root para su ejecución.")

    def _run_cmd(self, cmd, success_msg="", error_msg=""):
        """Ejecuta comandos del sistema de forma segura y gestiona sus excepciones."""
        try:
            result = subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            if success_msg:
                logger.info(success_msg)
            return result.stdout.strip()
        except subprocess.CalledProcessError as e:
            logger.error(f"{error_msg} - Detalles: {e.stderr.strip()}")
            raise CLIError(f"{error_msg}: {e.stderr.strip()}")

    def create_user(self, username: str):
        """
        Registra un usuario, asigna la contraseña por defecto y obliga a su cambio
        en el primer inicio de sesión.
        """
        self._run_cmd(["useradd", "-m", "-s", "/bin/bash", username],
                      error_msg=f"Error al crear el usuario {username}")
        
        chpasswd_cmd = ["chpasswd"]
        try:
            proc = subprocess.Popen(chpasswd_cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            out, err = proc.communicate(input=f"{username}:{self.default_password}\n")
            if proc.returncode != 0:
                raise CLIError(f"Error al asignar la contraseña: {err.strip()}")
        except Exception as e:
            logger.error(f"Excepción al configurar contraseña predeterminada para {username}: {e}")
            raise CLIError("Fallo en la asignación de contraseña predeterminada.")

        self._run_cmd(["passwd", "-e", username],
                      error_msg=f"Error al forzar el cambio de contraseña para {username}")

        exp_days = config.get('General', 'password_expiration_days')
        warn_days = config.get('General', 'warning_days')
        
        # Parámetros chage:
        # -M: Días máximos de validez
        # -W: Días de anticipación para advertencia
        # -I: Días inactivos tras expiración (0 implica bloqueo inmediato)
        self._run_cmd(["chage", "-M", exp_days, "-W", warn_days, "-I", "0", username],
                      success_msg=f"Usuario {username} creado y configurado correctamente.",
                      error_msg=f"Error al configurar políticas de caducidad para {username}")

    def list_users(self):
        """Muestra los usuarios estándar, definidos por UID entre 1000 y 59999."""
        users = []
        for p in pwd.getpwall():
            if 1000 <= p.pw_uid < 60000 and p.pw_name != 'nobody':
                users.append(p.pw_name)
        
        if users:
            print("--- Usuarios estándar del sistema ---")
            for u in users:
                print(f"- {u}")
            logger.info("Consulta de usuarios ejecutada correctamente.")
        else:
            print("No se encontraron usuarios estándar en el sistema.")
            logger.info("Consulta de usuarios vacía (sin coincidencias).")

    def block_user(self, username: str):
        """Deshabilita el acceso a la cuenta de usuario especificada."""
        self._run_cmd(["usermod", "-L", username],
                      success_msg=f"Acceso bloqueado para el usuario {username}.",
                      error_msg=f"Error al bloquear al usuario {username}")

    def unblock_user(self, username: str):
        """Habilita nuevamente el acceso a la cuenta de usuario especificada."""
        self._run_cmd(["usermod", "-U", username],
                      success_msg=f"Acceso habilitado para el usuario {username}.",
                      error_msg=f"Error al habilitar al usuario {username}")

    def delete_user(self, username: str):
        """Elimina el usuario y borra su directorio personal del sistema."""
        self._run_cmd(["userdel", "-r", username],
                      success_msg=f"Usuario {username} eliminado de forma permanente.",
                      error_msg=f"Error al eliminar al usuario {username}")

        sudoers_file = f"/etc/sudoers.d/{username}_lab"
        try:
            if os.path.exists(sudoers_file):
                os.remove(sudoers_file)
                logger.info(f"Directiva de sudoers eliminada para {username}.")
        except Exception as e:
            logger.warning(f"No fue posible eliminar la directiva de sudoers para {username}: {e}")

    def grant_privileges(self, username: str):
        """
        Otorga permisos específicos para ejecutar la herramienta CLI en calidad de root.
        """
        sudoers_file = f"/etc/sudoers.d/{username}_lab"
        rule = f"{username} ALL=(root) NOPASSWD: /usr/local/bin/usermanager\n"
        
        try:
            with open(sudoers_file, 'w') as f:
                f.write(rule)
            os.chmod(sudoers_file, 0o440)
            logger.info(f"Permisos administrativos delegados a {username}.")
        except Exception as e:
            logger.error(f"Error escribiendo regla sudoers para {username}: {e}")
            raise CLIError(f"Fallo en la delegación de permisos: {e}")
