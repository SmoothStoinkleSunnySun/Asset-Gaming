from PySide6.QtWidgets import QTreeWidget


class AssetTree(QTreeWidget):
    def mousePressEvent(self, event):
        # Deselect items in tree when clicking outside its area
        if not self.indexAt(event.pos()).isValid() and self.itemAt(event.pos()) is None:
            self.selectionModel().clear()

        super(AssetTree, self).mousePressEvent(event)
