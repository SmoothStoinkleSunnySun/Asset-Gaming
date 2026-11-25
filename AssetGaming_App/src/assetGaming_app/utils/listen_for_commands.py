import tempfile
from collections.abc import Callable
from pathlib import Path

from assetGaming_common.constants.command_folder import command_folder


def listen_for_commands(command_parser: Callable[[list[str]], None]):
    """
    Listen for incoming commands from other apps.

    :param command_parser: Call either the cli or ui command parser.
    """

    command_folder_path: Path = Path(tempfile.gettempdir()) / command_folder
    # Make directory if it does not exist yet
    command_folder_path.mkdir(exist_ok=True)

    # Look through files in directory
    for item in command_folder_path.iterdir():
        if not item.is_file():
            continue

        work_item: Path = command_folder_path / item
        with open(work_item) as fin:
            contents: list[str] = fin.readlines()

            if contents is not None:
                command_parser(contents)

        # Delete file after command has been read
        work_item.unlink()
