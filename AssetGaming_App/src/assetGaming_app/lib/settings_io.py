import warnings
import jsonpickle
import traceback
from shutil import copy
from pathlib import Path

from assetGaming_app import version
from assetGaming_app.utils.clean_attributes import clean_attributes
from assetGaming_app.utils.logging.log_if_bool import log
from assetGaming_app.data.settings import ToolSettings, ProjectSettings_deleted_attributes, DebugFlags, \
    DebugFlags_deleted_attributes
from assetGaming_app.constants.tool import settings_file_name, renamed_types, executable_path
from assetGaming_app.utils.logging.log_exception import log_exception

# True when "settings" is a new file,
# instead of one loaded from disk from a previous session.
new_file: bool = True


def import_file() -> ToolSettings:
    """Import settings file, fix a broken / outdated file, or create a new one."""
    debug_settings_load: bool = True
    debug_settings_old_types: bool = True

    # Destroys "DeprecationWarning: keys will default to True in jsonpickle 5.0.0"
    warnings.filterwarnings("ignore", category=DeprecationWarning)

    settings_path: str = Path(Path(executable_path) / settings_file_name).as_posix()

    data: ToolSettings = ToolSettings()

    # If settings file hasn't been created, use default values.
    if Path(settings_path).exists():
        with open(settings_path, "r", encoding="utf-8") as f:
            try:
                file_txt = f.read()

                # Check if file contains renamed types
                settings_dirty: bool = False
                for t in renamed_types:
                    if t in file_txt:
                        settings_dirty = True
                        file_txt = file_txt.replace(t, renamed_types[t])

                if settings_dirty:
                    # Save copy of old file.
                    # So that it does not get overwritten.
                    settings_path_broken: str = f"{settings_path[:-5]}_old"
                    while Path(settings_path_broken).exists():
                        settings_path_broken += "_old"
                    settings_path_broken += ".json"

                    copy(settings_path, settings_path_broken)

                    log(debug_settings_old_types, f"Renamed old types and saved old file as \"{settings_path_broken}\"")

                data = jsonpickle.decode(file_txt)

                global new_file
                new_file = False

                if not isinstance(data, ToolSettings):
                    raise TypeError("Data loaded as incorrect type!")

            except Exception:
                # Save copy of broken file.
                # So that it does not get overwritten.
                settings_path_broken = f"{settings_path[:-5]}_broken"
                while Path(settings_path_broken).exists():
                    settings_path_broken += "_broken"
                settings_path_broken += ".json"

                copy(settings_path, settings_path_broken)

                # Create new settings file
                data = ToolSettings()

                # Logs
                if debug_settings_load:
                    log_exception([f"\nFailed to load settings\n{traceback.format_exc()}",
                              f"Saved broken file as '{settings_path_broken}'",
                                   data.projects[0].project_name])

    # Set version
    data.script_version = version.__version__

    # Delete old attributes
    data = clean_attributes(data, ProjectSettings_deleted_attributes, ToolSettings)
    data.debug_flags = clean_attributes(data.debug_flags, DebugFlags_deleted_attributes, DebugFlags)

    # Clean up debug flags
    data.debug_flags = data.debug_flags.clean()

    return data


# Global settings variable
settings: ToolSettings = import_file()


def set_settings(data: ToolSettings):
    """Set the global settings variable."""
    global settings
    settings = data

def write_file(data: ToolSettings):
    """Write settings file to disk."""

    with open(Path(Path(executable_path) / settings_file_name).as_posix(), "w", encoding="utf-8") as settings_file:
        settings_file.write(jsonpickle.encode(data))
