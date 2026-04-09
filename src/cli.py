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

    # Create user
    parser_create = subparsers.add_parser("create", help="Crear un nuevo usuario")
    parser_create.add_argument("username", type=str, help="Nombre del usuario a crear")

    # List users
    subparsers.add_parser("list", help="Listar todos los usuarios regulares del sistema")

    # Block user
    parser_block = subparsers.add_parser("block", help="Bloquear un usuario manualmente")
    parser_block.add_argument("username", type=str, help="Nombre del usuario a bloquear")

    # Unblock user
    parser_unblock = subparsers.add_parser("unblock", help="Activar un usuario bloqueado")
    parser_unblock.add_argument("username", type=str, help="Nombre del usuario a activar")

    # Delete user
    parser_delete = subparsers.add_parser("delete", help="Eliminar un usuario")
    parser_delete.add_argument("username", type=str, help="Nombre del usuario a eliminar")

    # Grant Privileges
    parser_grant = subparsers.add_parser("grant", help="Otorgar privilegios sudo para ejecutar solo este laboratorio")
    parser_grant.add_argument("username", type=str, help="Nombre del usuario")

    args = parser.parse_args()

    try:
        manager = UserManager()
        
        if args.command == "create":
            manager.create_user(args.username)
            print(f"✅ Usuario '{args.username}' creado con éxito.")
            print(f"👉 Contraseña por defecto aplicada. Debe ser cambiada en el primer login.")
        
        elif args.command == "list":
            manager.list_users()

        elif args.command == "block":
            manager.block_user(args.username)
            print(f"🚫 Usuario '{args.username}' bloqueado exitosamente.")

        elif args.command == "unblock":
            manager.unblock_user(args.username)
            print(f"🔓 Usuario '{args.username}' activado exitosamente.")

        elif args.command == "delete":
            manager.delete_user(args.username)
            print(f"🗑️ Usuario '{args.username}' eliminado del sistema.")

        elif args.command == "grant":
            manager.grant_privileges(args.username)
            print(f"⭐ Privilegios otorgados a '{args.username}' para usar el usermanager.")

    except CLIError as e:
        print(f"❌ Error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"❌ Unhandled Error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
