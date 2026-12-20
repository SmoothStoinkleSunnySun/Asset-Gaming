import re
from pathlib import Path
import copy as copy_value
from shutil import copy

from assetGaming_app.data.exceptions import UnsetPath
from assetGaming_app.data.settings import FlagGroups
from assetGaming_app.lib import settings_io
from assetGaming_app.utils.logging.log_debug_flag import log_flag
from assetGaming_app.utils.logging.log_files import log_action


flags: FlagGroups = FlagGroups.FoldersFromSource

def folders_from_source(path_source: str) -> list[str]:
    # Check that paths are set to something
    if path_source in ("Unset path", ""):
        error_message: str = "Source path not set!"
        log_flag("debug_unset_path", error_message, flags)
        raise UnsetPath(error_message)

    # e.g. "C:/Users/USER/dummy project/source/pear"
    dir_names: list[Path] = [d for d in Path(path_source).iterdir() if d.is_dir()]
    # e.g. "ag_apple_mdl_publish.fbx"
    file_names: list[str] = [d.name for d in Path(path_source).iterdir() if d.is_file()]

    sorted_assets: list[str] = []

    for f in file_names:

        # If enabled, remove project name from string so a folder isn't created for it
        if settings_io.settings.projects[settings_io.settings.active_project].folders_from_source_ignore_prefix:
            # Find project name at the beginning of string
            project_name_search = re.search(r"^([^._]+_)", f, re.I)
            # Skip if file does not have project name
            if project_name_search is None:
                continue

            # e.g. "ag_" of ag_apple_mdl_publish
            project_name: str = project_name_search.group(1)
            # Remove project_name
            f = f[len(project_name):]

        # Skip if filename ends with an underscore
        if Path(f).name.endswith("_"):
            continue

        # Split by "_"
        # Skip if there are 1 or less substrings
        # e.g. skip [] and [publish]
        file_substrings: list[str] = f.split("_")
        if file_substrings is None or len(file_substrings) <= 1:
            continue
        else:
            log_flag("debug_substrings", f"File substrings are: {file_substrings}", flags)

        # Find the "publish" substring
        # e.g. publish.txt
        index_publish: int = -1
        for index, s in enumerate(file_substrings):
            if "publish" in s.lower():
                index_publish = index
                break

        # Skip if "publish" substring not found
        if index_publish <= -1:
            continue

        log_flag("debug_substrings", f"file_substrings was {file_substrings}", flags)

        # Clean up substrings list
        # Needs to be more than 2 substrings to clean up the list
        # e.g. apple_publish does not qualify, apple_tex_publish and apple_publish_ch does
        if index_publish > -1 and len(file_substrings) > 2:
            # Temporary while list is being modified
            file_substrings_modified: list[str] = []

            for index, s in enumerate(file_substrings):
                add: bool = True

                if settings_io.settings.projects[settings_io.settings.active_project].folders_from_source_ignore_stage:
                    # Unless there is only 1 substring left of publish, remove 1 substring left of publish,
                    # e.g. apple_publish_ch will only delete _ch
                    if index_publish > 1 and index is index_publish - 1:
                        add = False

                # Remove all substrings right of publish
                if index > index_publish:
                    add = False

                if add:
                    file_substrings_modified.append(s)

            file_substrings = copy_value.copy(file_substrings_modified)

        log_flag("debug_substrings", f"file_substrings is now {file_substrings}", flags)

        # Support multiple parents of asset folders
        # Last substring is always publish
        # e.g. ag_ui_button_tex_publish.fbx
        path_substrings: str = ""
        for ss in range(len(file_substrings) - 1):
            path_substrings += f"{file_substrings[ss]}/"

        log_flag("debug_substrings", f"path_substrings is {path_substrings}", flags)
        dir_path: Path = Path(path_source) / path_substrings

        # Make publish _archive folders
        publish_archive_path: Path = Path(f"{dir_path.as_posix()}/publish/_archive")

        # If folders are not present, make them
        if not publish_archive_path.exists():
            publish_archive_path.mkdir(parents=True)
            # dir_names is outdated whenever you make new folders
            dir_names = [d for d in Path(path_source).iterdir() if d.is_dir()]

        # If enabled, add project prefix back into file name
        if settings_io.settings.projects[settings_io.settings.active_project].folders_from_source_ignore_prefix:
            f = project_name + f

        # ag_apple_mdl_publish and .fbx
        file_root: str = Path(f).stem
        file_extension: str = Path(f).suffix

        # Iterate over existing directories in Source
        for d in dir_names:
            
            # Find the asset folder we just made
            if not file_substrings[0].lower() == d.name.lower():
                continue

            # Look for publish folder in Source path + /grass/
            # We just made it, so it should exist
            if not "publish" in str([d for d in Path(dir_path).iterdir() if d.is_dir()]).lower():
                continue

            log_flag("debug_found_publish_dir", "Found publish folder", flags)

            # Source + /grass/publish/ag_grass_mdl_publish.fbx
            publish_path: Path = dir_path / f"publish/{f}"
            # Source + /ag_grass_mdl_publish.fbx
            assets_path: Path = Path(path_source) / f

            # If published file already exists, version and archive it
            if publish_path.exists():
                # Look for older versions, find highest number
                # Source + /branch/publish/_archive/

                publish_archive_dir: Path = publish_path.parents[0] / "_archive/"
                file_names_publish_archive: list[str] = [d.name for d in Path(publish_archive_dir).iterdir() if d.is_file()]

                version_num: int = 0
                for archived_file_version in file_names_publish_archive:
                    # Check that file name is the same
                    # e.g. ag_apple_AlbedoTransparency_publish_v01 and ag_apple_MetallicSmoothness_publish_v03 are not the same
                    if file_root not in archived_file_version:
                        continue

                    # Look for v000 from the end of the string
                    num_search_result = re.search(r"v(\d+).*$", Path(archived_file_version).stem, re.I)
                    if num_search_result is not None:
                        if int(num_search_result.group(1)) > version_num:
                            version_num = int(num_search_result.group(1))

                # Rename and copy to _archive
                renamed_publish_path: Path = dir_path / f"publish/{file_root}_v{str(version_num + 1).zfill(2)}{file_extension}"

                # Has not already been renamed
                if not renamed_publish_path.exists():
                    # ag_apple_mdl_publish.fbx -> ag_apple_mdl_publish_v01.fbx
                    publish_path.rename(renamed_publish_path)

                # Source + /basket/publish/_archive/ag_basket_mdl_publish_v01.fbx
                publish_archive_path: Path = Path(renamed_publish_path.parents[0] / f"_archive/{renamed_publish_path.name}")

                if publish_archive_path.exists():
                    log_action(f"Overwrote old published file '{publish_archive_path}' with new publish from source '{renamed_publish_path}'")
                else:
                    log_action(f"Copied new publish from source '{renamed_publish_path}' to its asset publish folder '{publish_archive_path}'")

                # Move old publish file to _archive
                copy(renamed_publish_path, publish_archive_path)

                # Delete _publish_v01 file in publish folder
                # e.g. Source + /apple/publish/ag_apple_mdl_publish_v01.fbx
                renamed_publish_path.unlink()

            sorted_assets.append("/" + path_substrings)

            # Copy asset into its /asset/publish folder
            copy(assets_path, publish_path)

            # Delete _publish file in assets folder
            # e.g. Source + /ag_apple_mdl_publish.fbx
            assets_path.unlink()
            break

    # Clean up duplicate entries
    sorted_assets: list[str] = list(dict.fromkeys(sorted_assets))

    log_flag("debug_folders_created", f"Created asset folders for {sorted_assets}" if len(sorted_assets) > 0 else "No asset folders created.", flags)
    return sorted_assets
