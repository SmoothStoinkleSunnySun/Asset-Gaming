import argparse

from assetGaming_app import version

from assetGaming_app.data.settings import FlagGroups
from assetGaming_app.cli import commands as cli_commands
from assetGaming_app.ui import main_window
from assetGaming_app.ui.cl import commands as ui_commands
from assetGaming_app.ui.main_window import main_window_ref
from assetGaming_app.utils.logging.log_debug_flag import log_flag
from assetGaming_app.utils.logging.log_files import log_action

flags: FlagGroups = FlagGroups.Main


def process_args(args_str: list[str] = None):
    """
    Process command line arguments.
    This may be called on start, or when the app is already running.
    """
    parser = argparse.ArgumentParser(parents=[cli_commands.parser, ui_commands.parser], add_help=False)

    log_flag("debug_process_args", f"process_args called", flags)
    args, unknown = parser.parse_known_args()

    # args_str is from listen_for_commands()
    if args_str is not None and args_str != "":
        args, unknown = parser.parse_known_args(args_str)
        log_flag("debug_external_commands", f"args string! {args_str}", flags)

    log_flag("debug_process_args", f"args are {args}, unknown are {unknown}", flags)

    # Reset window position and size to default
    if args.window_reset is not None and args.window_reset:
        main_window.reset_window(main_window_ref)

    if args.version is not None and args.version:
        print(f"App version:  {version.__version__}")

    if args.import_asset is not None and args.import_asset != "":
        log_action("Importing assets from command-line", spacing=True)

        assets: list[str] = str(args.import_asset).split(",")

        # Support backward slashes, by converting to forward slashes
        for a in assets:
            a = a.replace("\\", "/")

        main_window_ref.click_import(assets)

    if args.refresh is not None and args.refresh:
        main_window_ref.click_refresh()

    if args.folders_source is not None and args.folders_source:
        main_window_ref.click_folders_from_source()

    if args.folders_source_import is not None and args.folders_source_import:
        main_window_ref.click_folders_from_source(True)

    if args.folders_destination is not None and args.folders_destination:
        main_window_ref.click_folders_from_dest()
