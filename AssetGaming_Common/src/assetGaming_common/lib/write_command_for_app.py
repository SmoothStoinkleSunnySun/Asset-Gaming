import tempfile
from pathlib import Path

from assetGaming_common.constants.command_folder import command_folder


def write_command_for_app(command: str):
    """
    Write a command for the Asset Gaming app.
    Commands are not parsed by the app until it is running.
    """

    tmp_path: Path = Path()
    with tempfile.NamedTemporaryFile(delete=False, mode="w") as tmp:
        tmp_path = Path(tmp.name)
        tmp.write(command)

    tgt: Path = tmp_path.parent / command_folder
    tgt.mkdir(parents=True, exist_ok=True)
    tgt = tgt / tmp_path.name
    tmp_path.rename(tgt)
