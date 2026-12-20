import inspect
from pathlib import Path


def log(attribute: bool, print_string: str, filename: str = "") -> str:
    """
    Only print if 'attribute' True, add '<scriptName> ' to 'print_string'.

    :param attribute:
    :param print_string:
    :param filename: If set, uses this filename instead of getting it from inspect.stack()[1].filename. Useful if log() is not called from the source script.
    """
    if attribute:
        # Adds "<scriptName> " to print_string
        output_string = f"<{Path(filename if filename else inspect.stack()[1].filename).name.replace(".py", "")}> {print_string}"

        print(output_string)
        return output_string
    return ""
