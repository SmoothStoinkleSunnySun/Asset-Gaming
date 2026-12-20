import traceback
from pathlib import Path
from shutil import copy

from assetGaming_app.constants.tool import executable_path, constants_path
from assetGaming_app.data.exceptions import UnsetPath
from assetGaming_app.data.settings import FlagGroups
from assetGaming_app.lib import settings_io
from assetGaming_app.utils.logging.log_debug_flag import log_flag
from assetGaming_app.utils.logging.log_exception import log_exception
from assetGaming_app.utils.logging.log_files import log_action
from assetGaming_app.utils.replace_case_insensitive import replace_no_case

flags: FlagGroups = FlagGroups.ImportToDestination


def import_to_destination(asset_path: str):
    """Import asset_path, from Source folder, to Destination folder."""

    selected_project = settings_io.settings.projects[settings_io.settings.active_project]
    log_flag("debug_asset_path", f"Asset path is '{asset_path}'", flags)
    source_publish_folder = selected_project.asset_path_source + asset_path + "/publish/"
    log_flag("debug_source_publish_folder", f"Asset's publish folder path in Source is '{source_publish_folder}'", flags)

    audio_file_extensions: list[str]
    # Load list of audio file extensions from disk
    try:
        with open(Path(executable_path / constants_path / "audio_file_extensions.txt").as_posix(), "r") as extensions:
            audio_file_extensions = extensions.readlines()
    except OSError:
        log_flag("debug_paths_audio", "Failed to open audio_file_extensions.txt", flags)
        log_exception(traceback.format_exc())

    # Check that paths are set to something
    if selected_project.asset_path_source in ("Unset path", ""):
        error_message: str = "Source path not set!"
        log_flag("debug_script_actions", error_message, flags)
        raise UnsetPath(error_message)

    if selected_project.asset_path_destination in ("Unset path", ""):
        error_message: str = "Destination path not set!"
        log_flag("debug_script_actions", error_message, flags)
        raise UnsetPath(error_message)

    if selected_project.separate_audio_files and selected_project.asset_path_audio in ("Unset path", ""):
        error_message: str = "Audio path not set!"
        log_flag("debug_paths_audio", error_message, flags)
        raise UnsetPath(error_message)

    # Import everything in publish folder
    # Except _archive or archive folder
    for dir_path, dir_names, file_names in Path(source_publish_folder).walk():
        if "archive" in dir_path.as_posix().lower() or "_archive" in dir_path.as_posix().lower():
            log_flag("debug_archive_folder_skip",
                f"Skipped iteration because string has archive folder; dir_path: '{dir_path}' ", flags)
            continue

        for f in file_names:
            # Check if file is an audio file
            audio_file: bool = False
            for extension in audio_file_extensions:
                if "." + extension.lower().replace("\n", "") in f:
                    audio_file = True
                    log_flag("debug_audio_file", f"File is an audio file; File: {f}", flags)
                    break
                else:
                    log_flag("debug_audio_file", f"File {f} is not .{extension.lower().replace("\n", "")}", flags)
            target_path = selected_project.asset_path_audio if selected_project.separate_audio_files and audio_file else selected_project.asset_path_destination

            source = str(Path.joinpath(dir_path, f).as_posix())
            # Replace the source assets folder path in 'source' with the destination assets folder path
            dest: str = replace_no_case(Path(source).as_posix(), Path(selected_project.asset_path_source).as_posix(), Path(target_path).as_posix())
            # Remove publish folder, which should only be present in the source folder version of the asset path
            dest = replace_no_case(Path(dest).as_posix(), "publish/", "")

            # If audio file, remove "audio" from dest path
            if selected_project.separate_audio_files and audio_file and Path(dest).as_posix().lower().endswith("audio/" + f):
                replace_no_case(Path(dest).as_posix(), "audio/", "")

            log_flag("debug_paths_source_dest", f"Source path of asset is '{source}'", flags)
            log_flag("debug_paths_source_dest", f"Destination path of asset is '{dest}'", flags)

            # Make folders
            Path(dest).parent.mkdir(parents=True, exist_ok=True)
            log_action(f"Made folder at '{Path(dest).parent}'")

            if Path(dest).exists():
                log_action(f"Overwrote destination_file '{dest}' with source_file '{source}'")
            else:
                log_action(f"Copied source_file '{source}' to destination_file '{dest}'")

            copy(source, dest)

    log_flag("debug_asset_imported", f"Imported {asset_path}", flags)
