from pathlib import Path

from assetGaming_app import version


def increment_build_version():
    """Up the build version in version.py"""
    # Increment build number
    version_num: str = version.__version__

    version_num_substrings: list[str] = version_num.split(".")
    version_num = f"{version_num_substrings[0]}.{version_num_substrings[1]}.{int(version_num_substrings[2]) + 1}"
    version.__version__ = version_num

    # Change the number in the Python file
    version_path: Path = Path(__file__).parents[2] / "src/assetGaming_app/version.py"
    version_path = version_path.replace(version_path.with_suffix(".txt"))

    with open(version_path.as_posix(), "r+", encoding="utf-8") as version_file:
        lines: list[str] = version_file.readlines()

        for index, line in enumerate(lines):
            if line.startswith("__version__"):
                lines[index] = f"__version__ = \"{version_num}\""
                break

        version_file.seek(0)
        version_file.writelines(lines)

    version_path.rename(version_path.with_suffix(".py"))

    print(f"Incremented version number to '{version_num}'")

if __name__ == "__main__":
    increment_build_version()
