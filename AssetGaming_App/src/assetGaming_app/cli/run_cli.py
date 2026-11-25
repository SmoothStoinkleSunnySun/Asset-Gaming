import sys

from assetGaming_app.cli.parse_commands import process_args as cli_process_args
from assetGaming_app.utils.listen_for_commands import listen_for_commands
from assetGaming_app.utils.log_files import log_session


if __name__ == "__main__":
    try:
        log_session(True)

        cli_process_args()
        listen_for_commands(cli_process_args)

        sys.exit()

    finally:
        log_session(False)
