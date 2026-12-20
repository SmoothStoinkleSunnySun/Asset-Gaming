import traceback
from pathlib import Path

from PySide6 import QtCore, QtGui
from PySide6.QtCore import QSize, QPoint
from PySide6.QtGui import QPixmap, Qt
from PySide6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QCheckBox, QSpacerItem, QWidget, QPushButton, \
    QGridLayout
from PySide6.QtWidgets import QSizePolicy

from assetGaming_app.data.settings import ToolSettings, DebugFlagData
from assetGaming_app.utils.logging.log_exception import log_exception
from assetGaming_app.utils.logging.log_if_bool import log
from assetGaming_app.constants.debug_flags import f_main, f_project_settings, f_folders_from_dest, f_folders_from_source, \
    f_import_to_destination
from assetGaming_app.constants.tool import icons_path, backgrounds_path, app_icon_path
from assetGaming_app.lib.settings_io import write_file


class DebugFlagsSettingsWindow(QDialog):
    debug_btn_apply: bool = True

    def __init__(self, settings_disk: ToolSettings, settings_copy: ToolSettings):
        """Save a copy of the settings that are the same as the one on disk (settings_disk), and a copy to write_file unsaved changed to (settings_copy)."""
        super().__init__()

        self.settings_on_disk = settings_disk
        self.settings = settings_copy

        self.build_ui()

    def build_ui(self):
        self.resize(320, 320)

        # Fonts
        font_bold = QtGui.QFont()
        font_bold.setBold(True)

        font_header = QtGui.QFont()
        font_header.setBold(True)
        font_header.setPointSize(10)

        # Window
        self.setWindowTitle("Debug flags settings")
        self.setWindowIcon(QPixmap(app_icon_path.as_posix()))

        # Root
        self.rootLayout = QVBoxLayout()
        self.setLayout(self.rootLayout)

        self.checks: dict[QCheckBox, bool] = dict()

        def checks_from_dict(flags_dict: dict[str, bool], flags_data_dict: dict[str, DebugFlagData], txt_header: str, layout_parent: QHBoxLayout | QVBoxLayout):
            """Creates flag checkboxes from the input dict[str, bool]."""
            def set_flag_value(key: str, data: dict[str, bool], value:Qt.CheckState):
                data[key] = False if value.value <= 0 else True

            layout_loop = QVBoxLayout()
            layout_loop.setAlignment(QtCore.Qt.AlignmentFlag.AlignRight | QtCore.Qt.AlignmentFlag.AlignTop)
            layout_parent.addLayout(layout_loop)

            # Header
            layout_loop_header = QHBoxLayout()
            layout_loop_header.setAlignment(QtCore.Qt.AlignmentFlag.AlignLeft)
            layout_loop.addLayout(layout_loop_header)
            lbl = QLabel(txt_header, self)
            lbl.setFont(font_header)
            lbl.setFixedWidth(155)
            layout_loop_header.addWidget(lbl)

            # Checks
            layout_loop = QVBoxLayout()
            layout_loop.setAlignment(QtCore.Qt.AlignmentFlag.AlignRight | QtCore.Qt.AlignmentFlag.AlignTop)
            layout_parent.addLayout(layout_loop)

            for f in flags_dict:
                try:
                    flag_data: DebugFlagData = flags_data_dict[f]

                    check = QCheckBox(self)
                    # y=f makes sure the function uses the value at the time it was assigned, not what
                    # f will be at the end of this for loop.
                    check.checkStateChanged.connect(lambda y, k=f, x=flags_dict: set_flag_value(k, x, y))

                    default_val: bool = flags_dict[f]
                    check.setChecked(default_val)
                    self.checks[check] = default_val

                    check.setLayoutDirection(Qt.RightToLeft)
                    check.setToolTip(flag_data.tooltip_text)
                    check.setMinimumWidth(200)
                    check.setMaximumHeight(20)
                    check.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)

                    # Remove "debug_" and capitalize first character of string
                    if f.startswith("debug_"):
                        f = f.replace("debug_", "")
                        f = f[:1].upper() + f[1:]
                    check.setText(f)

                    layout_loop.addWidget(check)

                    # Space to the right
                    spacer = QSpacerItem(300, 0, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Maximum)
                    layout_loop.addItem(spacer)
                except KeyError:
                    log_exception(traceback.format_exc())
                    continue

        layout_top = QHBoxLayout()
        layout_top.setAlignment(QtCore.Qt.AlignmentFlag.AlignTop)
        self.rootLayout.addLayout(layout_top)

        # First row
        layout = QVBoxLayout()
        layout.setAlignment(QtCore.Qt.AlignmentFlag.AlignTop)
        layout_top.addLayout(layout)

        # Main
        checks_from_dict(self.settings.debug_flags.main,
                         f_main,
                         "Main window", layout)

        # Spacer
        spacer = QSpacerItem(0, 30)
        layout.addItem(spacer)

        # Project settings
        checks_from_dict(self.settings.debug_flags.project_settings,
                         f_project_settings,
                         "Project settings", layout)

        # Spacer
        spacer = QSpacerItem(20, 0, QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        layout_top.addItem(spacer)

        # Second row
        layout = QVBoxLayout()
        layout_top.addLayout(layout)

        # Folders from Destination
        checks_from_dict(self.settings.debug_flags.folders_from_dest,
                         f_folders_from_dest,
                         "Folders from Destination", layout)

        # Spacer
        spacer = QSpacerItem(0, 30)
        layout.addItem(spacer)

        # Folders from Source
        checks_from_dict(self.settings.debug_flags.folders_from_source,
                         f_folders_from_source,
                         "Folders from Source", layout)

        # Spacer
        spacer = QSpacerItem(0, 30)
        layout.addItem(spacer)

        # Import to Destination
        checks_from_dict(self.settings.debug_flags.import_to_destination,
                         f_import_to_destination,
                         "Import to Destination", layout)

        layout.addWidget(QWidget())
        # checks_from_dict adds two layout items
        # Avoid setting stretch on Spacer items
        layout.setStretch(0, 5)
        layout.setStretch(1, 5)
        layout.setStretch(3, 5)
        layout.setStretch(4, 5)
        layout.setStretch(6, 5)
        layout.setStretch(7, 5)
        layout.setStretch(8, 85)

        # Spacer
        spacer = QSpacerItem(20, 0, QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        layout_top.addItem(spacer)

        # Third row
        layout = QVBoxLayout()
        layout_top.addLayout(layout)

        layout.addWidget(QWidget())
        layout.setStretch(0, 5)
        layout.setStretch(1, 5)
        layout.setStretch(2, 95)

        # Spacer
        spacer = QSpacerItem(0, 30)
        self.rootLayout.addItem(spacer)

        # Bottom
        layout_bot = QHBoxLayout()
        self.rootLayout.addLayout(layout_bot)

        # Flag operations
        layout = QGridLayout()
        layout.setAlignment(QtCore.Qt.AlignmentFlag.AlignLeft | QtCore.Qt.AlignmentFlag.AlignBottom)
        layout_bot.addLayout(layout)

        btn = QPushButton("Uncheck all", self)
        btn.clicked.connect(self.click_uncheck_all)
        layout.addWidget(btn, 0, 0)

        btn = QPushButton("Check all", self)
        btn.clicked.connect(self.click_check_all)
        layout.addWidget(btn, 0, 1)

        btn = QPushButton("Set default", self)
        btn.clicked.connect(self.click_set_default)
        layout.addWidget(btn, 1, 0)

        btn = QPushButton("Set inverted", self)
        btn.clicked.connect(self.click_set_inverted)
        layout.addWidget(btn, 1, 1)

        # Apply
        layout = QHBoxLayout()
        layout.setAlignment(QtCore.Qt.AlignmentFlag.AlignRight | QtCore.Qt.AlignmentFlag.AlignBottom)
        layout_bot.addLayout(layout)

        btn = QPushButton("Apply", self)
        btn.clicked.connect(self.click_apply)
        btn.setDefault(True)
        layout.addWidget(btn)

    def paintEvent(self, event):
        painter = QtGui.QPainter(self)

        size = self.size()
        multiplier = 0.33
        img = QPixmap(Path(backgrounds_path / "ag_bg_debugFlagsSettings.png").as_posix())
        pixmap = img.scaled(QSize(int(size.width()*multiplier),int(size.height()*multiplier)), QtCore.Qt.AspectRatioMode.KeepAspectRatioByExpanding)

        painter.drawPixmap(QPoint(-30, 370), pixmap)

    def click_uncheck_all(self):
        """Set all debug flags False."""
        for c in self.checks:
            c.setChecked(False)

    def click_check_all(self):
        """Set all debug flags True."""
        for c in self.checks:
            c.setChecked(True)

    def click_set_default(self):
        """Set all debug flags to default."""
        for c in self.checks:
            c.setChecked(self.checks[c])

    def click_set_inverted(self):
        """Invert all debug flags."""
        for c in self.checks:
            c.setChecked(not bool(c.isChecked()))

    def click_apply(self):
        self.settings_on_disk = self.settings

        write_file(self.settings_on_disk)

        log(True, "le apply debug flag settings")
