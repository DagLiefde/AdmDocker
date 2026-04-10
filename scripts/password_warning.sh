#!/bin/bash
# Este script se ejecuta al iniciar una sesión interactiva
# Muestra un mensaje personalizado si la contraseña está próxima a expirar

WARNING_DAYS=10

if [ -n "$USER" ] && [ "$USER" != "root" ]; then
    # chage -l outputs something like:
    # Password expires                                : May 15, 2026
    # Se usa env LC_ALL=C para asegurar que la salida nunca se rompa si el idioma del OS cambia.
    EXP_DATA=$(env LC_ALL=C chage -l "$USER" | grep "Password expires" | awk -F: '{print $2}')
    
    # Check if string does not contain "never"
    if [[ ! "$EXP_DATA" =~ "never" ]]; then
        EXP_DATE_SECONDS=$(date -d "$EXP_DATA" +%s 2>/dev/null)
        CURRENT_DATE_SECONDS=$(date +%s)
        
        if [ -n "$EXP_DATE_SECONDS" ]; then
            DIFF_SECONDS=$((EXP_DATE_SECONDS - CURRENT_DATE_SECONDS))
            DIFF_DAYS=$((DIFF_SECONDS / 86400))
            
            if [ "$DIFF_DAYS" -le "$WARNING_DAYS" ] && [ "$DIFF_DAYS" -ge 0 ]; then
                echo ""
                echo "=========================================================="
                echo "⚠️ AVISO DE SEGURIDAD IMPORTANTE ⚠️"
                echo "=========================================================="
                echo "Su contraseña expirará en $DIFF_DAYS días."
                echo "Por favor, realice el cambio de contraseña de inmediato."
                echo "Recuerde las políticas de seguridad:"
                echo "- Sin espacios en blanco."
                echo "- Al menos un carácter especial."
                echo "- Al menos una letra mayúscula."
                echo "=========================================================="
                echo ""
            fi
        fi
    fi
fi
