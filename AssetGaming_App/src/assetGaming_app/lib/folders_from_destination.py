from pathlib import Path

from assetGaming_app.data.exceptions import UnsetPath
from assetGaming_app.data.settings import FlagGroups
from assetGaming_app.lib import settings_io
from assetGaming_app.utils.log_debug_flag import log_flag
from assetGaming_app.utils.log_files import log_action


flags: FlagGroups = FlagGroups.FoldersFromDest


def folders_from_dest(source_path: str, dest_path: str):
    # Check that paths are set to something
    if source_path in ("Unset path", ""):
        error_message: str = "Source path not set!"
        log_flag("debug_unset_path", error_message, flags)
        raise UnsetPath(error_message)

    if dest_path in ("Unset path", ""):
        error_message: str = "Destination path is not set!"
        log_flag("debug_unset_path", error_message, flags)
        raise UnsetPath(error_message)

    source_path = Path(source_path)
    dest_path = Path(dest_path)

    for dir_path, dir_names, file_names in Path.walk(dest_path):
        # Skip dest_path folder
        if dir_path.as_posix() == dest_path.as_posix():
            continue

        # Results in e.g. apple\mdl\
        root_minus_source: str = dir_path.as_posix().replace(dest_path.as_posix(), "")
        # Source + apple\mdl\
        structure: Path = Path(source_path.as_posix() + root_minus_source)

        structure.mkdir(exist_ok=True)
        log_structure: str = f"Made asset folder at '{structure.as_posix()}'"
        log_action(log_structure)
        log_flag("debug_folders_created", log_structure, flags)

        # Make publish, work, _archive folders in childest folders
        if not dir_names:

            work: Path = Path(structure / "work/_archive")
            work.mkdir(parents=True, exist_ok=True)
            log_action(f"Made work, _archive folder at '{work.as_posix()}'")

            publish: Path = Path(structure / "publish/_archive")
            publish.mkdir(parents=True, exist_ok=True)
            log_action(f"Made publish, _archive folder at '{publish.as_posix()}'")
