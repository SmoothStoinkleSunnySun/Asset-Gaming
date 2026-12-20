from assetGaming_app import version
from assetGaming_app.cli import commands
from assetGaming_app.data.settings import FlagGroups
from assetGaming_app.lib import settings_io
from assetGaming_app.lib.destination_import_asset import import_to_destination
from assetGaming_app.lib.folders_from_destination import folders_from_dest
from assetGaming_app.lib.folders_from_source import folders_from_source
from assetGaming_app.utils.logging.log_debug_flag import log_flag
from assetGaming_app.utils.logging.log_files import log_action

flags: FlagGroups = FlagGroups.Main


def process_args(args_str: list[str] = None):
    """Process command line arguments."""
    parser = commands.parser

    log_flag("debug_process_args", f"process_args called", flags)
    args, unknown = parser.parse_known_args()

    # args_str is from listen_for_commands()
    if args_str is not None and args_str != "":
        args, unknown = parser.parse_known_args(args_str)
        log_flag("debug_external_commands", f"args string! {args_str}", flags)

    log_flag("debug_process_args", f"args are {args}, unknown are {unknown}", flags)

    if args.version is not None and args.version:
        print(f"App version:  {version.__version__}")

    if args.import_asset is not None and args.import_asset != "":
        log_action("Importing assets from command-line", spacing=True)

        assets: list[str] = str(args.import_asset).split(",")

        # Support backward slashes, by converting to forward slashes
        for a in assets:
            a = a.replace("\\", "/")

        for a in assets:
            import_to_destination(a)

    if args.folders_source is not None and args.folders_source:
        folders_from_source(settings_io.settings.projects[settings_io.settings.active_project].asset_path_source)

    if args.folders_source_import is not None and args.folders_source_import:
        sorted_assets: list[str] | None = folders_from_source(
            settings_io.settings.projects[settings_io.settings.active_project].asset_path_source)

        if sorted_assets is not None and len(sorted_assets) > 0:
            for a in sorted_assets:
                import_to_destination(a)

    if args.folders_destination is not None and args.folders_destination:
        selected_project = settings_io.settings.projects[settings_io.settings.active_project]
        folders_from_dest(selected_project.asset_path_source, selected_project.asset_path_destination)
