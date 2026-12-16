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

    # bpy module causes recursion
    finder: ModuleFinder = ModuleFinder(excludes=["bpy"])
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
    # Copy scripts to dist/assetGaming_common/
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

    # Scripts
    scripts_path: Path = src_path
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

    # Dependencies for everything in src/assetGaming_blender
    dependencies_scripts: set[Path] = set()
    for search_script in scripts_to_search:
        dependencies_scripts = dependencies_scripts | discover_dependencies(search_script)

    print("\nscripts_path dependencies:")
    for s in dependencies_scripts:
        print(f"    {s}")

    copy_package(dist_path, dependencies_scripts)

    # Make assetGaming_common import relative in dist/assetGaming_blender/export_sort_import.py
    # Note: This is a quickfix implementation because there is only one (1) import that needs this.
    script_path: Path = Path(".").resolve() / "dist/assetGaming_blender/export_sort_import.py"
    script_path = script_path.replace(script_path.with_suffix(".txt"))

    with open(script_path.as_posix(), "r+", encoding="utf-8") as script_file:
        lines: list[str] = script_file.readlines()

        for index, line in enumerate(lines):
            if line.startswith("from assetGaming_common"):
                lines[index] = lines[index].replace("from assetGaming_common", "from ..assetGaming_common")
                break

        script_file.seek(0)
        script_file.writelines(lines)

    script_path = script_path.rename(script_path.with_suffix(".py"))

    print(f"\nMade import relative in '{script_path.as_posix()}'")

    print(f"\nFinished making distribution! Results are in '{dist_path.as_posix()}'")

if __name__ == "__main__":
    make_distribution()
