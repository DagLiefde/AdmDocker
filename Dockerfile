FROM debian:bookworm-slim

ENV DEBIAN_FRONTEND=noninteractive

# Instalación de paquetes de sistema y dependencias
# python3: Intérprete para la utilidad de administración
# sudo: Gestión de privilegios en el sistema
# libpam-pwquality: Herramienta de políticas PAM para verificación de contraseñas
RUN apt-get update && apt-get install -y \
    python3 \
    sudo \
    libpam-pwquality \
    passwd \
    && rm -rf /var/lib/apt/lists/*

# Configuración del módulo de autenticación PAM (libpam-pwquality)
# ucredit=-1: Exige al menos un carácter en mayúscula
# ocredit=-1: Exige al menos un carácter especial
# dictcheck=0: Inhabilita la restricción de validación por diccionario
RUN sed -i 's/password\s*requisite\s*pam_pwquality.so.*/password requisite pam_pwquality.so retry=3 minlen=8 ucredit=-1 ocredit=-1 dcredit=0 lcredit=0 dictcheck=0/' /etc/pam.d/common-password

RUN mkdir -p /opt/user_manager/src /opt/user_manager/scripts /var/log

COPY src/ /opt/user_manager/src/
COPY scripts/ /opt/user_manager/scripts/

RUN chmod +x /opt/user_manager/src/cli.py
RUN chmod +x /opt/user_manager/scripts/password_warning.sh

# Creación de enlace simbólico para la ejecución global de la herramienta
RUN ln -s /opt/user_manager/src/cli.py /usr/local/bin/usermanager

# Integración del script de notificación en el entorno del sistema
RUN cp /opt/user_manager/scripts/password_warning.sh /etc/profile.d/password_warning.sh

CMD ["/bin/bash"]
