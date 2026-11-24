import re


def replace_no_case(string: str, replace_in_string: str, replace_with: str) -> str:
    """String replace, but case-insensitive."""
    insensitive = re.compile(re.escape(replace_in_string), re.IGNORECASE)
    return insensitive.sub(replace_with, string)
