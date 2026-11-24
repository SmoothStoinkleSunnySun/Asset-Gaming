from pathlib import Path


def clean_path(path: str | Path, copy_friendly: bool = False) -> str:
    """
    Clean up and format path strings correctly.

    :param path:
    :param copy_friendly: bool Return path with backward slashes instead of forward slashes, for generic file dialog compatibility.
    """

    # If default value, do nothing
    if path in ("Unset path", ""):
        return path

    if isinstance(path, str):
        path = Path(path)

    # Resolve symlinks
    path = path.resolve()
    # Must be a directory
    if path.is_file():
        path = path.parents[0]
    # Posix
    path = path.as_posix()

    if copy_friendly:
        path = path.replace("/", "\\")

    return path
