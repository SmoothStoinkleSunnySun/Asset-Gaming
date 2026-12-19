"""Make a set of files ready to be distributed in 'dist' folder."""
import sys
from modulefinder import ModuleFinder
from pathlib import Path
from shutil import copy, copytree, rmtree

dist_path: Path = Path(Path(__file__).parents[1] / "dist")
src_path: Path = Path(Path(__file__).parents[1] / "src")


def discover_dependencies(script: Path, file_paths: set[Path] = None) -> set[Path]:
    """Discover all assetGaming_common script dependencies of a given script."""
    if file_paths is None:
        file_paths = set()

    # Already in the list
    if file_paths.__contains__(str(script)):
        return file_paths

    finder: ModuleFinder = ModuleFinder()
    finder.run_script(script.as_posix())

    # Only looking for assetGaming_common imports
    if not finder.modules.__contains__("assetGaming_common"):
        return file_paths

    print(f"\nFor {script.name}, assetGaming_common modules are:")
    for name, mod in finder.modules.items():

        # Looking for assetGaming_common imports
        if "assetGaming_common" not in name:
            continue

        # Looking for script files only
        if mod.__file__.endswith("__init__.py") or (not mod.__file__.endswith(".py")):
            continue

        # Already in the list
        if file_paths.__contains__(mod.__file__):
            continue

        print(f"{name}")

        # Search the new script for more dependencies
        for f in discover_dependencies(Path(mod.__file__), file_paths):
            if f not in file_paths:
                file_paths.add(f)
        file_paths.add(Path(mod.__file__))

    return file_paths


def copy_package(destination_folder: Path, dependencies: set[Path]):
    """Copy all assetGaming_common dependencies to destination folder"""

    # Copy scripts to dist/assetGaming_maya/scripts/assetGaming_common/
    for dependency in dependencies:
        script_dir_source: Path = dependency.parents[0]

        # Make directories of script
        script_dir_dist: Path = destination_folder / str(script_dir_source).split("src\\")[1]
        script_dir_dist.mkdir(parents=True, exist_ok=True)

        # Copy file
        copy(Path(dependency).as_posix(), script_dir_dist.as_posix())

def make_distribution():
    print("Making distribution...\n")

    # Clear old dist folder of files
    if dist_path.exists():
        rmtree(dist_path)
        print(f"Removed all files in '{dist_path}'")

    # Make dist folder
    dist_path.mkdir(exist_ok=True)

    # Copy everything in /src to /dist
    copytree(src_path.as_posix(), dist_path.as_posix(), dirs_exist_ok=True)

    # Yoink imported scripts from assetGaming_common into dist

    # Autoinstall script is separate from the modules installed into Maya,
    # thus it needs another assetGaming_common folder in its directory
    autoinstall_local_script: Path = Path(src_path / "installation/local_drag_this_into_maya.py")
    autoinstall_mod_script: Path = Path(src_path / "installation/mod_drag_this_into_maya.py")
    dependencies_autoinstall: set[Path] = discover_dependencies(autoinstall_local_script) | discover_dependencies(autoinstall_mod_script)

    print("\nautoinstall_local_script & mod dependencies:")
    for d in dependencies_autoinstall:
        print(f"    {d}")

    copy_package(dist_path / "installation", dependencies_autoinstall)

    # Scripts
    scripts_path: Path = Path(src_path / "assetGaming_maya/scripts/assetGaming_maya")
    scripts_to_search: set[Path] = set()
    for dir_path, dir_names, file_names in Path(scripts_path).walk():
        # Skip if no files in this folder
        if not file_names:
            continue

        for file_name in file_names:
            # Looking for script files only
            if file_name == "__init__.py" or not file_name.endswith(".py"):
                continue

            scripts_to_search.add(dir_path / file_name)

    # Dependencies for everything in src/assetGaming_maya/scripts/assetGaming_maya
    dependencies_scripts: set[Path] = set()
    for search_script in scripts_to_search:
        dependencies_scripts = dependencies_scripts | discover_dependencies(search_script)

    print("\nscripts_path dependencies:")
    for s in dependencies_scripts:
        print(f"    {s}")

    copy_package(dist_path / "assetGaming_maya/scripts/", dependencies_scripts)

    print(f"\nFinished making distribution! Results are in '{dist_path.as_posix()}'")

if __name__ == "__main__":
    make_distribution()
