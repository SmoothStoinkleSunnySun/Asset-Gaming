import sys
import tempfile
from pathlib import Path

from assetGaming_common.constants.command_folder import command_folder

from assetGaming_app import version
from assetGaming_app.cli import commands
from assetGaming_app.data.settings import FlagGroups
from assetGaming_app.lib import settings_io
from assetGaming_app.lib.destination_import_asset import import_to_destination
from assetGaming_app.lib.folders_from_destination import folders_from_dest
from assetGaming_app.lib.folders_from_source import folders_from_source
from assetGaming_app.ui import main_window
from assetGaming_app.ui.main_window import main_window_ref
from assetGaming_app.utils.log_debug_flag import log_flag
from assetGaming_app.utils.log_files import log_action

flags: FlagGroups = FlagGroups.Main

def listen_for_commands():
    """Listen for incoming commands from other apps."""

    command_folder_path: Path = Path(tempfile.gettempdir()) / command_folder
    # Make directory if it does not exist yet
    command_folder_path.mkdir(exist_ok=True)

    # Look through files in directory
    for item in command_folder_path.iterdir():
        if not item.is_file():
            continue

        work_item: Path = command_folder_path / item
        with open(work_item) as fin:
            # This is list[str]
            contents = fin.readlines()

            if contents is not None:
                process_args(contents)

        # Delete file after command has been read
        work_item.unlink()

def process_args(args_str: list[str] = None) -> bool:
    """
    Process command line arguments.
    This may be called on start, or when the app is already running.

    :return: True if UI should be started afterward.
    """
    parser = commands.parser

    log_flag("debug_process_args", f"process_args called", flags)
    args, unknown = parser.parse_known_args()

    # args_str is from listen_for_commands()
    if args_str is not None and args_str != "":
        args, unknown = parser.parse_known_args(args_str)
        log_flag("debug_external_commands", f"args string! {args_str}", flags)

    log_flag("debug_process_args", f"args are {args}, unknown are {unknown}", flags)

    # Do not start UI if any args were passed.
    # Calling --ui overrides this
    start_ui: bool = (not len(sys.argv) > 1) and not (args_str is not None and args_str != "")

    # If UI is running, reset window position and size to default
    if args.window_reset is not None and args.window_reset:
        if main_window_ref.isVisible():
            main_window.reset_window(main_window_ref)

    if args.version is not None and args.version:
        print(f"App version:  {version.__version__}")

    if args.import_asset is not None and args.import_asset != "":
        log_action("Importing assets from command-line", spacing=True)

        assets: list[str] = str(args.import_asset).split(",")

        # Support backward slashes, by converting to forward slashes
        for a in assets:
            a = a.replace("\\", "/")

        # If UI is running, go through that for status text
        if main_window_ref.isVisible():
            main_window_ref.click_import(assets)
        else:
            for a in assets:
                import_to_destination(a)

    if args.refresh is not None and args.refresh:
        if main_window_ref.isVisible():
            main_window_ref.click_refresh()

    if args.folders_source is not None and args.folders_source:
        # If UI is running, go through that for status text
        if main_window_ref.isVisible():
            main_window_ref.click_folders_from_source()
        else:
            folders_from_source(settings_io.settings.projects[settings_io.settings.active_project].asset_path_source)

    if args.folders_source_import is not None and args.folders_source_import:
        # If UI is running, go through that for status text
        if main_window_ref.isVisible():
            main_window_ref.click_folders_from_source(True)
        else:
            sorted_assets: list[str] | None = folders_from_source(settings_io.settings.projects[settings_io.settings.active_project].asset_path_source)

            if sorted_assets is not None and len(sorted_assets) > 0:
                for a in sorted_assets:
                    import_to_destination(a)

    if args.folders_destination is not None and args.folders_destination:
        if main_window_ref.isVisible():
            main_window_ref.click_folders_from_dest()
        else:
            selected_project = settings_io.settings.projects[settings_io.settings.active_project]
            folders_from_dest(selected_project.asset_path_source, selected_project.asset_path_destination)

    # Open UI after processing command-line arguments
    if args.ui is not None and args.ui:
        start_ui = True

    return start_ui
