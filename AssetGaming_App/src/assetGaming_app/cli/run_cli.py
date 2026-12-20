import sys

from assetGaming_app.cli.parse_commands import process_args as cli_process_args
from assetGaming_app.utils.listen_for_commands import listen_for_commands
from assetGaming_app.utils.logging.log_files import log_session
from assetGaming_app.utils.logging.log_exception import exec_hook


if __name__ == "__main__":
    sys.excepthook = exec_hook

    try:
        log_session(True)

        cli_process_args()
        listen_for_commands(cli_process_args)

        sys.exit()

    finally:
        log_session(False)
