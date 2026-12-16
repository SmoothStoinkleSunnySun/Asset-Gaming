import subprocess, sys
from pathlib import Path

from scripts.utils.create_version_file import create_version_file
from scripts.utils.increment_build_version import increment_build_version


def make_cli_build(skip_increment = False):
    print("Starting CLI build...")

    if not skip_increment:
        increment_build_version()

    create_version_file(Path(__file__).parent)

    # Make build with pyinstaller
    # Working directory is Path(__file__).parent; this file's folder path.
    p = subprocess.Popen(f"powershell.exe -ExecutionPolicy RemoteSigned -file \"build_cli_command.ps1\"",
                         cwd=Path(__file__).parent,
                         stdout=sys.stdout)
    p.communicate()

    print(f"\nFinished making CLI build!")

if __name__ == "__main__":
    make_cli_build()
