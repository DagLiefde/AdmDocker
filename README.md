# Sistema de Administración de Usuarios

## Descripción del proyecto
Herramienta de línea de comandos (CLI) diseñada para la gestión segura y unificada de usuarios en entornos operativos basados en Linux (Debian). El proyecto es desplegado sobre contenedores Docker para asegurar la constancia e inmutabilidad en la ejecución. Fue desarrollado utilizando lenguajes como Python y módulos en Bash, con una arquitectura orientada a la separación de responsabilidades y la abstracción operativa de sistema.

## Objetivo
Implementar un sistema principal administrativo que simplifique el manejo de credenciales y controles de acceso, forzando la aplicación de políticas de seguridad estandarizadas mediante recursos de bajo nivel de Linux.

## Funcionalidades
- **Gestión centralizada de cuentas**: Creación, listado, inhabilitación y eliminación permanente de usuarios estándar.
- **Políticas de contraseñas strictas**:
  - Forzado de modificación de credenciales en el primer inicio de sesión.
  - Implementación de caducidad automática de contraseña.
  - Bloqueo de sesión al expirar el tiempo prudencial de la credencial.
  - Alertas preventivas previas a la expiración, generadas al acceder interactivamente con terminales de shell.
  - Validación automatizada a nivel de kernel mediante PAM, para exigir mayúsculas, caracteres especiales, y supresión de componentes en blanco.
- **Delegación de permisos controlada**: Habilidad para conceder privilegios limitados de `sudo`, facilitando uso de la herramienta administrativa a cuentas de menor nivel corporativo, sin comprometer el control base de superusuario.
- **Auditoría ininterrumpida**: Trazabilidad completa de operaciones registradas centralizadamente dentro de `/var/log/user_manager.log`.

## Requisitos
- Sistema anfitrión con Docker operativo (Mac/Linux).
- Intérprete de línea de comandos Bash, Zsh o similares.

## Instalación

### 1. Construcción de la imagen de Docker
Posiciónese dentro de la raíz del proyecto y ejecute la instrucción de compilación correspondiente:

```bash
docker build -t usermanager-lab:1.0 .
```

### 2. Ejecución del contenedor
Lance la sesión en modo interactivo. Por defecto, esto otorgará una sesión a nivel de administrador:

```bash
docker run -it --name lab_session usermanager-lab:1.0
```

## Uso

La interfaz provee binarios registrados e invocables directamente bajo el nombre `usermanager`.

### Creación de cuentas
Regsitra una nueva cuenta e inyecta parámetros de expiración inmediata.
```bash
usermanager create tomascadavid
```

### Inventario de usuarios del sistema
Muestra únicamente usuarios convencionales registrados operando bajo identificadores (UIDs) convencionales.
```bash
usermanager list
```

### Modificación de controles de acceso
Modifica directrices de `sudoers` para permitir comandos administrativos restringidos de ejecución sobre esta herramienta para la cuenta dada.
```bash
usermanager grant tomascadavid
```

### Interacción como usuario normal
Transiciónese a la shell de un usuario estándar para auditar y verificar exigencias operativas y restricciones (por ejemplo, imposición obligatoria en el cambio de clave bajo el primer ingreso):
```bash
su - tomascadavid
```

### Suspensión y habilitación
Bloquea temporalmente o habilita un entorno previamente suspendido.
```bash
usermanager block tomascadavid
usermanager unblock tomascadavid
```

### Remoción permanente del entorno del usuario
Purga y extrae la totalidad del registro relacionado y el árbol directo jerárquico.
```bash
usermanager delete tomascadavid
```

## Consideraciones de seguridad
- El módulo administrador asume validación preliminar en el espacio base de root. Las ejecuciones colaterales requieren que la autorización emane siempre de un permiso delegado o preconfiguración en sudo.
- Permisos configurados vía PAM establecen validos para cualquier modo de autenticación conectada al kernel, mitigando vectores remotos.
- El ingreso y procesamiento de instrucciones a subprocesos Linux están saneados en Python con `subprocess.run`, evadiendo la mayoría de vulnerabilidades del shell parsing (como el command injection).
