import traceback
from types import TracebackType

from assetGaming_app.utils.logging.log_files import write_log
from assetGaming_app.utils.logging.log_if_bool import log


def exec_hook(exec_type: type[BaseException], value: BaseException, tb: TracebackType):
    """
    Catch uncaught exceptions data from sys.excepthook.
    Assigned in run_ui.py & run_cli.py.
    """
    exec_log: list[str] = list[str](traceback.format_exception(exec_type, value, tb))
    exec_log.insert(0, "\n")
    if exec_log.__contains__(f"{__file__}"):
        print("\nNot logging errors caused by this file!\n")
        return

    log_exception(exec_log)

def log_exception(print_string: str | list[str]) -> None:
    """Write exception to every log."""
    if isinstance(print_string, str):
        print_string = [print_string]

    for s in print_string:
        log(True, s)
        write_log("debug", s)
        write_log("actions", s)
