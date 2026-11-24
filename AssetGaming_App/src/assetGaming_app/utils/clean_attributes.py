import dataclasses
from typing import Any, TypeVar


def clean_attributes(data: object, deleted_attributes: set[str] = None, dataclass = None) -> Any:
    """Clean up deleted attributes from older versions of Asset Gaming App."""

    # Attributes from saved settings file
    settings_file_attr: set = set([a for a in dir(data) if not a.startswith('__') and not callable(getattr(data, a))])

    # Used attributes
    used_attr: set = set([a.name for a in dataclasses.fields(dataclass)])

    # Unused attributes in saved settings file
    deleted_attr_present: set = settings_file_attr.difference(used_attr)

    # Delete unused that are known to be deprecated
    for d in deleted_attr_present:
        if d in deleted_attributes:
            data.__delattr__(d)

    return data
