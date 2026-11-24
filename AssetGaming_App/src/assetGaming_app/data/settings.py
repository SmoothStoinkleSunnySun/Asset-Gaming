from dataclasses import dataclass, field
from enum import Enum
from unittest import case


@dataclass()
class DebugFlagData:
    tooltip_text: str
    default: bool = False

from assetGaming_app.constants.debug_flags import f_main, f_project_settings, f_folders_from_dest, f_folders_from_source, \
    f_import_to_destination


def add_flags(flags: dict[str, DebugFlagData], settings_dict: dict[str, bool] = None) -> dict[str, bool]:
    """Add flags dict[str, DebugFlagData] to settings' DebugFlags dict[str, bool]."""
    result: dict[str, bool] = {} if settings_dict is None else settings_dict

    def add(flag_add: str, flag_data: bool = False):
        if flag_add not in result:
            result[flag_add] = flag_data

    for f in flags:
        add(f, flags[f].default)

    # Delete flags from settings (flag_dict) that are not present in tool_variables' DebugFlagData
    # so that old/deprecated flags can be cleaned up
    old_flags: set[str] = set()
    for flaggies in result:
        if not flags.__contains__(flaggies):
            old_flags.add(flaggies)

    for old_flag in old_flags:
        del result[old_flag]

    return result


class FlagGroups(Enum):
    Main = 1
    ProjectSettings = 2
    FoldersFromDest = 3
    FoldersFromSource = 4
    ImportToDestination = 5

DebugFlags_deleted_attributes: set[str] = {"safer_files"}


@dataclass()
class DebugFlags:
    main: dict[str, bool] = field(default_factory=dict)
    project_settings: dict[str, bool] = field(default_factory=dict)
    folders_from_dest: dict[str, bool] = field(default_factory=dict)
    folders_from_source: dict[str, bool] = field(default_factory=dict)
    import_to_destination: dict[str, bool] = field(default_factory=dict)

    def clean(self):
        """Remove old debug flags and add new ones."""
        self.main = add_flags(f_main, self.main)
        self.project_settings = add_flags(f_project_settings, self.project_settings)
        self.folders_from_dest = add_flags(f_folders_from_dest, self.folders_from_dest)
        self.folders_from_source = add_flags(f_folders_from_source, self.folders_from_source)
        self.import_to_destination = add_flags(f_import_to_destination, self.import_to_destination)

        return self

    def __post_init__(self):
        self.clean()

    def get_flag_groups(self, group: FlagGroups) -> dict[str, bool] | None:
        """
        Get flags dict by group.
        This is a replacement for passing dict[str, bool] flag data to log_debug_flags directly.
        """
        match group:
            case FlagGroups.Main:
                return self.main
            case FlagGroups.ProjectSettings:
                return self.project_settings
            case FlagGroups.FoldersFromDest:
                return self.folders_from_dest
            case FlagGroups.FoldersFromSource:
                return self.folders_from_source
            case FlagGroups.ImportToDestination:
                return self.import_to_destination
            case _:
                raise RuntimeError

ProjectSettings_deleted_attributes: set[str] = {"logs_session", "path_logs"}


@dataclass()
class ProjectSettings:
    project_name: str = "Unnamed project"

    asset_path_source: str = "Unset path"
    asset_path_destination: str = "Unset path"

    separate_audio_files: bool = False
    asset_path_audio: str = "Unset path"

    folders_from_source_ignore_prefix: bool = True
    folders_from_source_ignore_stage: bool = False

@dataclass()
class ToolSettings:
    script_version: str = "UNSET"
    active_project: int = 0
    projects: list[ProjectSettings] = field(default_factory=lambda: [ProjectSettings()])

    debug_flags: DebugFlags = field(default_factory=DebugFlags)

    window_pos: tuple[int, int] = (0, 0)
    window_size: tuple[int, int] = (700, 700)
