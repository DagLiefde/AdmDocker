# Sistema de Administración de Usuarios (DevOps Lab)

Este es un sistema basado en Linux (Debian) empaquetado mediante Docker que permite gestionar usuarios usando un CLI robusto programado en Python adhiriéndose a principios SOLID.

## 🎯 Objetivo y Funciones Principales

- **Gestión de Cuentas:** Crear, listar, eliminar, bloquear y desbloquear usuarios.
- **Gestión de Contraseñas:** 
  - Asigna contraseñas iniciales y fuerza a cambiarlas en el primer login.
  - Implementa caducidad de contraseñas.
  - Bloquea al usuario cuando la contraseña caduca.
  - Advierte al usuario mediante un script custom (10 días antes de que expire) mostrado al iniciar la terminal interactiva de su cuenta.
  - Obliga a usar caracteres especiales y mayúsculas por configuración PAM, que captura y valida el uso de espacios a nivel de sistema.
- **Privilegios Sudo Seguros:** Puede conceder permisos sobre el archivo CLI sin entregar root completo.
- **Logs:** Registra las acciones exitosas y errores en `/var/log/user_manager.log`.

## 🏗️ Requisitos previos

- Docker instalado en MacOS
- Git (Opcional, si estás bajando o administrando el repo)
- Terminal (iTerm2, zsh nativo de Mac)

## 🐳 Despliegue con Docker

### Paso 1: Construir la imagen de Docker

Ubícate en la raíz del proyecto (donde vive este `README` y el `Dockerfile`) y ejecuta:

```bash
docker build -t usermanager-lab:1.0 .
```

### Paso 2: Ejecutar el contenedor

Montaremos el contenedor de forma interactiva y como root.

```bash
docker run -it --name lab_session usermanager-lab:1.0
```

*Una vez ejecutado, tendrás la cónsola de Shell (`root@...:/#`).*

## 💡 Cómo usar el sistema CLI (`usermanager`)

Ya dentro del contenedor, puedes usar directamente el binario simulado **`usermanager`**.

### 1. Crear un usuario
```bash
usermanager create tomascadavid
```
Creará el usuario, fijará la política de expiración, requerirá cambio de pwd e iniciará estado activo.

### 2. Listar Usuarios del Sistema
```bash
usermanager list
```

### 3. Otorgar permisos al usuario
```bash
usermanager grant tomascadavid
```
Esto creará directivas de `sudoers` de modo que *tomascadavid*  podrá correr `sudo usermanager ...` sin pedir contraseña.

### 4. Prueba desde la perspectiva del usuario

Cambia momentáneamente al usuario creado para simular un "Login":
```bash
su - tomascadavid
```
- Inmediatamente el OS te pedirá **cambiar la contraseña provisional** (`ChangeMe123!`).
- Aquí intentar escribir una que no siga las reglas fallará gracias a las políticas PAM implementadas en el kernel del contenedor. (Debe contener especial y mayuscula y sin espacios).

Tras cambiar la contraseña e iniciar bash, el sistema verificará en `/etc/profile.d/` nuestra política custom de días y lanzará la **advertencia personalizada** de seguridad.

### 5. Bloquear y Desbloquear
```bash
usermanager block tomascadavid
usermanager unblock tomascadavid
```

### 6. Eliminar usuario
```bash
usermanager delete tomascadavid
```

## 🧠 Explicación de la Arquitectura del Proyecto

Este proyecto no es solo un shell script lineal. Se programó usando **Python Avanzado**, separando las responsabilidades usando OOP/Principios SOLID. 

- **/src/cli.py**: Entrada del aplicativo; se encarga del parseo estricto e independizado de parámetros usando `argparse`. No conoce la implementación de negocio ni de OS, sólo rutea usando el `UserManager`.
- **/src/user_manager.py**: Lógica de aplicación o negocio (SRP - Single Responsibility Principle). Usa abstracciones como `_run_cmd` para interactuar seguramante con subprocesos de Linux (Dependency Inversion y Abstraction Layer de OS Syscalls).
- **/src/config_loader.py** y **config.ini**: Mantiene fuera de entorno de compilado los "Magic Numbers" y Magic Strings como rutas o días por defecto.
- **/scripts/password_warning.sh**: Script de capa OS agregado a `/etc/profile.d/` para que emita advertencias inmersivas al inicio (Login Time) basándose en `chage` pero respetando los mandatos de mostrar un warning diseñado por nosotros.
- **/src/logger_config.py**: Módulo central de eventos e historial de operaciones.
