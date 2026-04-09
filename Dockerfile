FROM debian:bookworm-slim

# Evitar prompts interactivos durante la instalación
ENV DEBIAN_FRONTEND=noninteractive

# Instalar dependencias necesarias:
# - python3 para ejecutar nuestro CLI
# - sudo para la gestión de privilegios
# - libpam-pwquality para forzar las políticas de contraseñas a nivel OS
RUN apt-get update && apt-get install -y \
    python3 \
    sudo \
    libpam-pwquality \
    passwd \
    && rm -rf /var/lib/apt/lists/*

# Configurar PAM (Pluggable Authentication Modules) para la política de contraseñas:
# - ucredit=-1 : Exigir al menos 1 mayúscula
# - ocredit=-1 : Exigir al menos 1 caracter especial
# - dictcheck=0 : Evitar que rechace palabras de diccionario, concentrándose en el formato.
RUN sed -i 's/password\s*requisite\s*pam_pwquality.so.*/password requisite pam_pwquality.so retry=3 minlen=8 ucredit=-1 ocredit=-1 dcredit=0 lcredit=0 dictcheck=0/' /etc/pam.d/common-password

# Crear directorios del proyecto
RUN mkdir -p /opt/user_manager/src /opt/user_manager/scripts /var/log

# Copiar el código fuente y scripts
COPY src/ /opt/user_manager/src/
COPY scripts/ /opt/user_manager/scripts/

# Dar permisos de ejecución
RUN chmod +x /opt/user_manager/src/cli.py
RUN chmod +x /opt/user_manager/scripts/password_warning.sh

# Crear un enlace simbólico global para que se invoque como un comando de sistema
RUN ln -s /opt/user_manager/src/cli.py /usr/local/bin/usermanager

# Configurar script de advertencia custom
# Al ingresar el usuario por interfaz interactiva o ssh o su, este script correrá
RUN cp /opt/user_manager/scripts/password_warning.sh /etc/profile.d/password_warning.sh

# Iniciar un punto de entrada que permita ejecutar la consola interactiva (bash)
# Como el sistema principal está diseñado para CLI
CMD ["/bin/bash"]
