"""Create and write_file actions.log and debug.log"""
import getpass
import inspect
import socket
import sys
from time import gmtime, strftime
from pathlib import Path

from assetGaming_app import version
from assetGaming_app.constants.tool import executable_path
from assetGaming_app.data.settings import ProjectSettings
from assetGaming_app.lib import settings_io
from assetGaming_app.utils.log_if_bool import log


def log_session(begin: bool) -> None:
    """Log session begin/end."""
    action_log: str = ""
    debug_log: str = ""

    session: str = f"\n{"\n" if begin else ""}-------------- SESSION {"BEGIN " if begin else "END --"}--------------"
    action_log += session
    debug_log += session

    if begin:
        begin_additions: str = f"\nUSER: {getpass.getuser()} PCNAME: {socket.gethostname()}"

        begin_additions += f"\nAsset Gaming App version: {version.__version__} ({Path(sys.argv[0]).name})"

        active_project = settings_io.settings.projects[settings_io.settings.active_project]
        begin_additions += f"\n({active_project.project_name}) Source path is '{active_project.asset_path_source}'"

        action_log += begin_additions
        debug_log += begin_additions

    write_log("actions", action_log)
    write_log("debug", debug_log)

    if begin:
        active_project: ProjectSettings = settings_io.settings.projects[settings_io.settings.active_project]
        log(True, f"Project: {active_project.project_name}")
        log(True, f"({active_project.project_name}) Source path is '{active_project.asset_path_source}'")


def log_action(print_string: str, filename: str = "", spacing: bool = False) -> None:
    """
    Add to actions.log.
    :param print_string:
    :param filename: If set, uses this filename instead of getting it from inspect.stack()[1].filename. Useful if log_action() is not called from the source script.
    :param spacing: Adds two newlines before and after the print_string.
    """
    action_log: str = ""
    if  spacing:
        action_log += "\n......................................................................................"
    # 2026/10/15 09:32:10
    action_log += f"\n{strftime("%Y/%m/%d UTC %H:%M:%S", gmtime())}"
    #  (DummyProject) <main.py>:
    action_log += f" ({settings_io.settings.projects[settings_io.settings.active_project].project_name}) <{Path(filename if filename else inspect.stack()[1].filename).name.replace(".py", "")}>:"
    action_log += f" {print_string}"
    if  spacing:
        action_log += "\n"

    write_log("actions", action_log)


def log_debug(print_string: str, flag_name: str, filename:str) -> None:
    """
    Add to debug.log.
    :param print_string:
    :param flag_name:
    :param filename: If set, uses this filename instead of getting it from inspect.stack()[1].filename. Useful if log_debug() is not called from the source script.
    """
    # 2026/10/15 09:32:10
    action_log: str = f"\n{strftime("%Y/%m/%d UTC %H:%M:%S", gmtime())}"
    #  (DummyProject) <debug_substrings>:
    action_log += f" ({settings_io.settings.projects[settings_io.settings.active_project].project_name}) <{Path(filename).name.replace(".py", "")}>"
    action_log += f" <{flag_name}>:"
    action_log += f" {print_string}"

    write_log("debug", action_log)


def write_log(log_file_name: str, log_txt: str) -> None:
    """
    Write to .log file.
    If it does not exist already, create it.
    """
    log_path: Path = Path(executable_path + "/logs")
    # Make directory if it does not exist yet
    log_path.mkdir(exist_ok=True)

    log_path = log_path / f"{log_file_name}.log"

    try:
        # a = append mode
        with open(log_path, "a", encoding="utf-8") as log_file:
            log_file.write(log_txt)

    except Exception:
        import traceback
        import logging

        logging.error(traceback.format_exc())
