import subprocess, sys
from scripts.utils.create_version_file import create_version_file

if __name__ == "__main__":
    # Make version file
    create_version_file()

    # Make build with pyinstaller
    p = subprocess.Popen("powershell.exe -ExecutionPolicy RemoteSigned -file \"build_cli_command.ps1\"", stdout=sys.stdout)
    p.communicate()
