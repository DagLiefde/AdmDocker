import subprocess
import pwd
import os
from logger_config import logger
from config_loader import config
from validators import validate_password, PasswordValidationError

class CLIError(Exception):
    """Exception raised for errors in CLI operations."""
    pass

class UserManager:
    def __init__(self):
        self._check_root()
        self.default_password = config.get('General', 'default_password')
        # Validate that the configured default password conforms to the policy
        try:
            validate_password(self.default_password)
        except PasswordValidationError as e:
            logger.error(f"Configured default password is invalid: {e}")
            raise CLIError("Invalid default password configuration.")

    def _check_root(self):
        """Ensures the script is run with root privileges."""
        if os.geteuid() != 0:
            logger.error("Attempted to run the program without root privileges.")
            raise CLIError("This program must be run as root.")

    def _run_cmd(self, cmd, success_msg="", error_msg=""):
        """Helper to run shell commands safely and handle errors."""
        try:
            result = subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            if success_msg:
                logger.info(success_msg)
            return result.stdout.strip()
        except subprocess.CalledProcessError as e:
            logger.error(f"{error_msg} - Details: {e.stderr.strip()}")
            raise CLIError(f"{error_msg}: {e.stderr.strip()}")

    def create_user(self, username: str):
        """
        Creates a new user with default password, forced change on first login,
        and configured aging policies.
        """
        # Create user
        self._run_cmd(["useradd", "-m", "-s", "/bin/bash", username],
                      error_msg=f"Failed to create user {username}")
        
        # Set default password
        chpasswd_cmd = ["chpasswd"]
        try:
            proc = subprocess.Popen(chpasswd_cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            out, err = proc.communicate(input=f"{username}:{self.default_password}\n")
            if proc.returncode != 0:
                raise CLIError(f"Failed to set password: {err.strip()}")
        except Exception as e:
            logger.error(f"Error setting default password for {username}: {e}")
            raise CLIError("Failed to set default password.")

        # Force password change on first login
        self._run_cmd(["passwd", "-e", username],
                      error_msg=f"Failed to force password change for {username}")

        # Configure password expiration, warning, and auto-block
        exp_days = config.get('General', 'password_expiration_days')
        warn_days = config.get('General', 'warning_days')
        # -M: Max days, -W: Warning days, -I: Inactive days after expiration (0 = immediate block)
        self._run_cmd(["chage", "-M", exp_days, "-W", warn_days, "-I", "0", username],
                      success_msg=f"User {username} created and configured successfully.",
                      error_msg=f"Failed to configure password aging for {username}")

    def list_users(self):
        """Lists all standard human users in the system."""
        # Typically, human users have UID >= 1000 and UID < 60000 in Linux
        users = []
        for p in pwd.getpwall():
            if 1000 <= p.pw_uid < 60000 and p.pw_name != 'nobody':
                users.append(p.pw_name)
        
        if users:
            print("--- Standard System Users ---")
            for u in users:
                print(f"- {u}")
            logger.info("Listed system users successfully.")
        else:
            print("No standard users found in the system.")
            logger.info("User listing requested, but no standard users found.")

    def block_user(self, username: str):
        """Manually blocks a user."""
        self._run_cmd(["usermod", "-L", username],
                      success_msg=f"User {username} has been blocked.",
                      error_msg=f"Failed to block user {username}")

    def unblock_user(self, username: str):
        """Activates a previously blocked user."""
        self._run_cmd(["usermod", "-U", username],
                      success_msg=f"User {username} has been unblocked.",
                      error_msg=f"Failed to unblock user {username}")

    def delete_user(self, username: str):
        """Deletes a user and their home directory."""
        self._run_cmd(["userdel", "-r", username],
                      success_msg=f"User {username} has been deleted.",
                      error_msg=f"Failed to delete user {username}")

        # Clean up any leftover sudoers file
        sudoers_file = f"/etc/sudoers.d/{username}_lab"
        try:
            if os.path.exists(sudoers_file):
                os.remove(sudoers_file)
                logger.info(f"Removed sudoers file for {username}.")
        except Exception as e:
            logger.warning(f"Could not remove sudoers file for {username}: {e}")

    def grant_privileges(self, username: str):
        """
        Grants the user privileges to execute ONLY this program as root.
        This provides restricted laboratory management privileges.
        """
        sudoers_file = f"/etc/sudoers.d/{username}_lab"
        # The script is expected to be installed at /usr/local/bin/usermanager
        rule = f"{username} ALL=(root) NOPASSWD: /usr/local/bin/usermanager\n"
        
        try:
            with open(sudoers_file, 'w') as f:
                f.write(rule)
            # Secure the permissions of the sudoers file
            os.chmod(sudoers_file, 0o440)
            logger.info(f"Granted restricted lab privileges to {username}.")
        except Exception as e:
            logger.error(f"Failed to write sudoers rule for {username}: {e}")
            raise CLIError(f"Failed to grant privileges: {e}")
