from PySide6.QtWidgets import QTreeWidgetItem


def find_children(entry: QTreeWidgetItem) -> QTreeWidgetItem:
    """Find the youngest children of entry."""

    count: int = entry.childCount()
    # If no children, return
    if count <= 0:
        return entry
    # If yes children, check the next child
    for index in range(0, count):
        child_item = entry.child(index)
        return find_children(child_item if child_item is not None else QTreeWidgetItem())
