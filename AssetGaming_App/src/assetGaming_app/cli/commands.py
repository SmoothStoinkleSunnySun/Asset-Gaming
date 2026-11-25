import argparse

from assetGaming_app.constants.tool import app_name, app_description


# Command line arguments support
parser = argparse.ArgumentParser(prog=app_name.lower().replace(" ", "_"), description=app_description)
parser.add_argument("--version", action="store_true", default=False, help="Print app version and exit.")
parser.add_argument("--import_asset", type=str, help="e.g. --import_asset=/apple/mdl,/apple/rig will import ag_apple_mdl_publish and ag_apple_rig_publish.", metavar="ASSET_PATH_RELATIVE")
parser.add_argument("--folders_source", action="store_true", help="Create asset folders from files in Source path.")
parser.add_argument("--folders_source_import", action="store_true", help="Create asset folders from files in Source path and import them.")
parser.add_argument("--folders_destination", action="store_true", help="Create asset folders from folders in Destination path.")
