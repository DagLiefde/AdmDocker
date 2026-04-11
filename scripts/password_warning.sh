#!/bin/bash
# Este script se invoca al iniciar una sesión interactiva en bash.
# Evalúa y alerta sobre la expiración inminente de la contraseña.

WARNING_DAYS=10

if [ -n "$USER" ] && [ "$USER" != "root" ]; then
    # Se impone LC_ALL=C para garantizar formato estándar en la salida de chage.
    EXP_DATA=$(env LC_ALL=C chage -l "$USER" | grep "Password expires" | awk -F: '{print $2}')
    
    if [[ ! "$EXP_DATA" =~ "never" ]]; then
        EXP_DATE_SECONDS=$(date -d "$EXP_DATA" +%s 2>/dev/null)
        CURRENT_DATE_SECONDS=$(date +%s)
        
        if [ -n "$EXP_DATE_SECONDS" ]; then
            DIFF_SECONDS=$((EXP_DATE_SECONDS - CURRENT_DATE_SECONDS))
            DIFF_DAYS=$((DIFF_SECONDS / 86400))
            
            if [ "$DIFF_DAYS" -le "$WARNING_DAYS" ] && [ "$DIFF_DAYS" -ge 0 ]; then
                echo ""
                echo "=========================================================="
                echo "AVISO DE SEGURIDAD DEL SISTEMA"
                echo "=========================================================="
                echo "Su contraseña actual expirará en $DIFF_DAYS días."
                echo "Se requiere modificación de credenciales de acceso de forma"
                echo "inmediata. Las políticas de seguridad exigidas son:"
                echo "- Supresión total de espacios en blanco."
                echo "- Inclusión de al menos un carácter especial."
                echo "- Inclusión de al menos una letra mayúscula."
                echo "=========================================================="
                echo ""
            fi
        fi
    fi
fi
