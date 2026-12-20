import inspect
import traceback

from assetGaming_app.data.settings import FlagGroups
from assetGaming_app.lib import settings_io
from assetGaming_app.utils.logging.log_exception import log_exception
from assetGaming_app.utils.logging.log_if_bool import log
from assetGaming_app.utils.logging.log_files import log_debug


def log_flag(flag: str, print_string: str, flag_group: FlagGroups) -> None:
    """Log based on 'flag' value."""

    flags_dict: dict[str, bool] = settings_io.settings.debug_flags.get_flag_groups(flag_group)
    if flags_dict is None:
        raise ValueError("Invalid flag group input!")

    try:
        filename: str = inspect.stack()[1].filename
        log(flags_dict[flag], print_string, filename)
        if flags_dict[flag]:
            log_debug(print_string, flag, filename)
    except KeyError:
        log_exception(traceback.format_exc())
