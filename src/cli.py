#!/usr/bin/env python3
import argparse
import sys
from user_manager import UserManager, CLIError

def main():
    parser = argparse.ArgumentParser(
        description="Sistema de Administración de Usuarios (Laboratorio DevOps)",
        formatter_class=argparse.RawTextHelpFormatter
    )
    
    subparsers = parser.add_subparsers(dest="command", required=True, help="Comandos disponibles")

    # Comando 'create'
    parser_create = subparsers.add_parser("create", help="Registra un nuevo usuario en el sistema")
    parser_create.add_argument("username", type=str, help="Nombre del usuario a crear")

    # Comando 'list'
    subparsers.add_parser("list", help="Muestra una lista de los usuarios regulares del sistema")

    # Comando 'block'
    parser_block = subparsers.add_parser("block", help="Deshabilita el acceso de un usuario")
    parser_block.add_argument("username", type=str, help="Nombre del usuario a bloquear")

    # Comando 'unblock'
    parser_unblock = subparsers.add_parser("unblock", help="Habilita el acceso de un usuario previamente bloqueado")
    parser_unblock.add_argument("username", type=str, help="Nombre del usuario a habilitar")

    # Comando 'delete'
    parser_delete = subparsers.add_parser("delete", help="Elimina un usuario y su directorio personal")
    parser_delete.add_argument("username", type=str, help="Nombre del usuario a eliminar")

    # Comando 'grant'
    parser_grant = subparsers.add_parser("grant", help="Asigna permisos sudo restringidos para la ejecución del CLI")
    parser_grant.add_argument("username", type=str, help="Nombre del usuario a otorgar permisos")

    args = parser.parse_args()

    try:
        manager = UserManager()
        
        if args.command == "create":
            manager.create_user(args.username)
            print(f"Usuario '{args.username}' creado con éxito.")
            print("Se ha aplicado la contraseña predeterminada. El usuario deberá cambiarla en su primer inicio de sesión.")
        
        elif args.command == "list":
            manager.list_users()

        elif args.command == "block":
            manager.block_user(args.username)
            print(f"Usuario '{args.username}' bloqueado correctamente.")

        elif args.command == "unblock":
            manager.unblock_user(args.username)
            print(f"Usuario '{args.username}' habilitado correctamente.")

        elif args.command == "delete":
            manager.delete_user(args.username)
            print(f"Usuario '{args.username}' eliminado del sistema.")

        elif args.command == "grant":
            manager.grant_privileges(args.username)
            print(f"Permisos de ejecución otorgados al usuario '{args.username}'.")

    except CLIError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error inesperado: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
