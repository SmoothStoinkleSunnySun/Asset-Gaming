import traceback
from pathlib import Path

from assetGaming_app.data.settings import ProjectSettings, FlagGroups
from assetGaming_app.lib import settings_io
from assetGaming_app.utils.logging.log_debug_flag import log_flag
from assetGaming_app.utils.logging.log_exception import log_exception
from assetGaming_app.utils.logging.log_if_bool import log
from assetGaming_app.utils.replace_case_insensitive import replace_no_case


flags: FlagGroups = FlagGroups.Main

def discover_assets() -> set[str]:
    """Create set of assets."""

    # Create set of assets in settings.asset_path_source
    assets: set[str] = set()
    selected_project: ProjectSettings = settings_io.settings.projects[settings_io.settings.active_project]

    # Always consider parent folder of 'publish' as an asset
    for root, dirs, files in Path.walk(Path(selected_project.asset_path_source)):
        if root.name.lower() != "publish":
            continue

        log_flag("debug_asset_discovery_paths", f"Asset path is {root}", flags)

        # Remove asset_path_source from root.parent
        # root includes publish folder, so .parent "removes" it.
        # Results in e.g. \apple\mdl
        asset_path_relative: str = replace_no_case(root.parent.as_posix(), Path(selected_project.asset_path_source).as_posix(), "")

        if asset_path_relative not in assets:
            assets.add(asset_path_relative)

    flag: str = "debug_asset_discovery_assets"

    try:
        # Print set of assets
        if settings_io.settings.debug_flags.main[flag]:
            log_flag(flag, "Assets:", flags)

            if len(assets) <= 0:
                print(f"No assets discovered.\n")
            else:
                for a in assets:
                    print(a)
    except KeyError:
        log_exception(traceback.format_exc())

    return assets
