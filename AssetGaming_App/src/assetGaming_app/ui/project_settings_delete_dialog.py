from pathlib import Path

from PySide6 import QtCore, QtGui
from PySide6.QtCore import QSize, QPoint
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QMessageBox

from assetGaming_app.constants.tool import icons_path, backgrounds_path


class ProjectSettingsDeleteWindow(QMessageBox):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Double check to shoo mistakes")
        self.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
        self.setIcon(QMessageBox.Question)
        self.setWindowIcon(QPixmap(Path(icons_path / "ag_icon_app.ico").as_posix()))

        # Background image
        self.background = QPixmap(Path(backgrounds_path / "ag_bg_projDelete.png").as_posix())

    def paintEvent(self, event):
        painter = QtGui.QPainter(self)

        size = self.size()
        multiplier = 0.7
        pixmap = self.background.scaled(QSize(int(size.width()*multiplier),int(size.height()*multiplier)), QtCore.Qt.AspectRatioMode.KeepAspectRatioByExpanding)

        painter.drawPixmap(QPoint(-70,-10), pixmap)
