"""UI-only command line arguments"""

import argparse

from assetGaming_app.constants.tool import app_name, app_description


# Command line arguments support
parser = argparse.ArgumentParser(add_help=False)
parser.add_argument("--window_reset", action="store_true", default=False, help="Reset window position and size to default.")
parser.add_argument("--refresh", action="store_true", help="Refresh asset list based on folders in Source path.")
