from enum import Enum
from pathlib import Path

from PySide6 import QtCore, QtWidgets, QtGui
from PySide6.QtCore import QPoint, QSize
from PySide6.QtGui import QPixmap, Qt
from PySide6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QSpacerItem, QComboBox, QPushButton, QWidget, QCheckBox, QMessageBox, QFileDialog

from assetGaming_common.utils.clean_path import clean_path

from assetGaming_app import version
from assetGaming_app.utils.log_if_bool import log
from assetGaming_app.ui.project_settings_delete_dialog import ProjectSettingsDeleteWindow
from assetGaming_app.data.settings import ToolSettings, ProjectSettings, FlagGroups
from assetGaming_app.constants.tool import backgrounds_path, app_icon_path
from assetGaming_app.utils.lerp import inv_lerp, lerp
from assetGaming_app.utils.log_debug_flag import log_flag
from assetGaming_app.lib.settings_io import write_file

flags: FlagGroups = FlagGroups.ProjectSettings

class Paths(Enum):
    Source = 1
    Destination = 2
    Audio = 3
    Logs = 4

class Checkboxes(Enum):
    SeparateAudio = 1
    IgnoreStage = 2
    IgnorePrefix = 3

class ProjectSettingsWindow(QDialog):
    # True when we're in the middle of updating enum_projects
    # select_project is called 3 times before set_data() is actually called,
    # so we do this to avoid it
    enum_projects_wait_for_update: bool = False

    text_input_project_name_wait_for_update: bool = False
    checkboxes_wait_for_update: bool = True
    wait_for_update: bool = True

    def __init__(self, settings_disk: ToolSettings, settings_copy: ToolSettings):
        """Save a copy of the settings that are the same as the one on disk (settings_disk), and a copy to write_file unsaved changed to (settings_copy)."""
        super().__init__()

        self.settings_on_disk = settings_disk
        self.settings = settings_copy

        self.build_ui()

        self.set_data()

    def build_ui(self):
        self.resize(820, 200)

        # Fonts
        font_bold = QtGui.QFont()
        font_bold.setBold(True)

        font_header = QtGui.QFont()
        font_header.setBold(True)
        font_header.setPointSize(12)

        # Window
        # Title set in self.set_data()
        self.setWindowIcon(QPixmap(app_icon_path.as_posix()))

        # Root
        self.rootLayout = QVBoxLayout()
        self.setLayout(self.rootLayout)

        # Top section
        layout = QHBoxLayout()
        layout.setAlignment(QtCore.Qt.AlignmentFlag.AlignTop | QtCore.Qt.AlignmentFlag.AlignLeft)
        self.rootLayout.addLayout(layout)

        # Version & project name
        layout_version = QVBoxLayout()
        layout_version.setAlignment(QtCore.Qt.AlignmentFlag.AlignRight)
        layout.addLayout(layout_version)

        # Version
        lbl = QLabel(f"Version: {version.__version__}", self)
        layout_version.addWidget(lbl)

        layout_proj_name = QHBoxLayout()
        layout_proj_name.setAlignment(QtCore.Qt.AlignmentFlag.AlignRight)
        layout_version.addLayout(layout_proj_name)

        # Project name
        tooltip_txt = "<p style='white-space:pre'>To differentiate between projects, only used in the Asset Gaming app</i>"

        lbl = QLabel("Project name", self)
        lbl.setToolTip(tooltip_txt)
        layout_proj_name.addWidget(lbl)
        self.text_input_project_name = txt_input = QLineEdit(self)
        txt_input.setMinimumSize(270, 25)
        txt_input.textChanged.connect(self.text_input_project_name_changed)
        txt_input.setToolTip(tooltip_txt)
        layout_proj_name.addWidget(txt_input)

        # Spacer
        spacer = QSpacerItem(5, 10, QtWidgets.QSizePolicy.Policy.Expanding)
        layout.addItem(spacer)

        # Project picker
        layout_project = QVBoxLayout()
        layout_project.setAlignment(QtCore.Qt.AlignmentFlag.AlignRight)
        layout.addLayout(layout_project)

        # Picker row
        layout_project_pick = QHBoxLayout()
        layout_project.addLayout(layout_project_pick)

        lbl = QLabel("Selected project :", self)
        layout_project_pick.addWidget(lbl)

        self.enum_projects = enum = QComboBox(self)
        enum.currentIndexChanged.connect(self.select_project)
        enum.setMaximumSize(170, 30)
        layout_project_pick.addWidget(enum)

        # Add / delete project row
        layout_project_add_delete = QHBoxLayout()
        layout_project.addLayout(layout_project_add_delete)

        # Add
        btn = QPushButton("Add", self)
        btn.clicked.connect(self.click_add_project)
        layout_project_add_delete.addWidget(btn)
        btn.setMaximumWidth(70)

        # Delete
        btn = QPushButton("Delete", self)
        btn.clicked.connect(self.click_delete_project)
        layout_project_add_delete.addWidget(btn)
        btn.setMaximumWidth(70)

        # Middle section
        layout_middle = QHBoxLayout()
        layout_middle.setAlignment(QtCore.Qt.AlignmentFlag.AlignLeft)
        self.rootLayout.addLayout(layout_middle)

        layout = QVBoxLayout()
        layout.setAlignment(QtCore.Qt.AlignmentFlag.AlignTop)
        layout_middle.addLayout(layout)

        # Spacer
        spacer = QSpacerItem(0, 10, QtWidgets.QSizePolicy.Policy.Expanding)
        layout.addItem(spacer)

        # Asset paths
        # Header
        lbl = QLabel("Asset paths", self)
        lbl.setFont(font_header)
        layout.addWidget(lbl)

        # Source path
        layout_source = QHBoxLayout()
        layout_source.setAlignment(QtCore.Qt.AlignmentFlag.AlignTop)
        layout.addLayout(layout_source)

        tooltip_txt = "<p style='white-space:pre'>Where published asset files are stored<br><br> <i>e.g. /apple/publish folders containing ag_apple_mdl_publish</i>"

        lbl = QLabel("Source", self)
        lbl_path_min_size = QSize(65, 25)
        lbl.setMinimumSize(lbl_path_min_size)
        lbl.setToolTip(tooltip_txt)
        layout_source.addWidget(lbl)

        self.text_input_path_source = txt_input = QLineEdit(self)
        txt_input_path_min_size = QSize(450, 25)
        txt_input.setMinimumSize(txt_input_path_min_size)
        txt_input.textChanged.connect(lambda: self.path_changed(Paths.Source))
        txt_input.setToolTip(tooltip_txt)
        layout_source.addWidget(txt_input)

        btn = QPushButton("Select path", self)
        btn_path_min_size = QSize(100, 25)
        btn.setMinimumSize(btn_path_min_size)
        btn.clicked.connect(lambda: self.path_select(Paths.Source))
        layout_source.addWidget(btn)

        # Spacer
        spacer = QSpacerItem(0, 5, QtWidgets.QSizePolicy.Policy.Expanding)
        layout.addItem(spacer)

        # Destination path
        layout_destination = QHBoxLayout()
        layout_destination.setAlignment(QtCore.Qt.AlignmentFlag.AlignLeft)
        layout.addLayout(layout_destination)

        lbl = QLabel("Destination", self)
        lbl.setMinimumSize(lbl_path_min_size)
        layout_destination.addWidget(lbl)

        self.text_input_path_destination = txt_input = QLineEdit(self)
        txt_input.setMinimumSize(txt_input_path_min_size)
        txt_input.textChanged.connect(lambda: self.path_changed(Paths.Destination))
        layout_destination.addWidget(txt_input)

        btn = QPushButton("Select path", self)
        btn.setMinimumSize(btn_path_min_size)
        btn.clicked.connect(lambda: self.path_select(Paths.Destination))
        layout_destination.addWidget(btn)

        # Spacer
        spacer = QSpacerItem(0, 5, QtWidgets.QSizePolicy.Policy.Expanding)
        layout.addItem(spacer)

        # Audio path
        layout_audio = QHBoxLayout()
        layout_audio.setAlignment(QtCore.Qt.AlignmentFlag.AlignLeft)
        layout.addLayout(layout_audio)

        lbl = QLabel("Audio", self)
        lbl.setMinimumSize(lbl_path_min_size)
        layout_audio.addWidget(lbl)

        self.text_input_path_audio = txt_input = QLineEdit(self)
        txt_input.setMinimumSize(txt_input_path_min_size)
        txt_input.textChanged.connect(lambda: self.path_changed(Paths.Audio))
        layout_audio.addWidget(txt_input)

        self.btn_audio_path = btn = QPushButton("Select path", self)
        btn.setMinimumSize(btn_path_min_size)
        btn.clicked.connect(lambda: self.path_select(Paths.Audio))
        layout_audio.addWidget(btn)

        # Separate audio checkbox
        layout_right = QVBoxLayout()
        layout_right.setAlignment(QtCore.Qt.AlignmentFlag.AlignTop)
        layout_middle.addLayout(layout_right)
        layout_middle.setStretch(0, 70)
        layout_middle.setStretch(1, 20)

        wgt = QWidget()
        wgt.setMinimumSize(150, 122)
        layout_right.addWidget(wgt)
        layout_right.addWidget(wgt)

        layout_separate_audio = QHBoxLayout()
        layout_separate_audio.setAlignment(QtCore.Qt.AlignmentFlag.AlignRight)
        layout_right.addLayout(layout_separate_audio)

        tooltip_txt = "<p style='white-space:pre'>Import audio assets to a path different from Destination<br><br> <i>e.g. <b>ag_apple_sfx_crunch_publish.wav</b> will be imported to<br> a different folder from <b>ag_apple_mdl_publish.fbx</b></i>"

        self.check_separateAudio = check = QCheckBox("Separate audio files", self)
        check.checkStateChanged.connect(lambda: self.click_check(Checkboxes.SeparateAudio))
        check.setLayoutDirection(Qt.RightToLeft)
        check.setToolTip(tooltip_txt)
        layout_separate_audio.addWidget(check)

        # Spacer
        spacer = QSpacerItem(0, 20)
        layout.addItem(spacer)

        # Folders from source options
        lbl = QLabel("Folders from Source", self)
        lbl.setFont(font_header)
        layout.addWidget(lbl)

        # Folders from source ignore projectName_
        layout_ignore_prefix = QHBoxLayout()
        layout_ignore_prefix.setAlignment(QtCore.Qt.AlignmentFlag.AlignLeft)
        layout.addLayout(layout_ignore_prefix)

        tooltip_txt = "<p style='white-space:pre'>Ignore first substring <b>projectName_</b><br><br> <i>e.g. ag_apple_mdl_publish_ts will ignore 'ag' when creating folders</i>"

        self.check_ignore_prefix = check = QCheckBox("Ignore projectName_", self)
        check.checkStateChanged.connect(lambda: self.click_check(Checkboxes.IgnorePrefix))
        check.setLayoutDirection(Qt.RightToLeft)
        check.setToolTip(tooltip_txt)
        layout_ignore_prefix.addWidget(check)

        # Folders from source ignore _stage_
        layout_ignore_stage = QHBoxLayout()
        layout_ignore_stage.setAlignment(QtCore.Qt.AlignmentFlag.AlignLeft)
        layout.addLayout(layout_ignore_stage)

        # <p style='white-space:pre'> turns off auto word wrapping
        tooltip_txt = "<p style='white-space:pre'>Ignore the substring left of <b>_publish_</b><br><br> <i>e.g. ag_apple_mdl_publish_ts will ignore 'mdl' when creating folders</i>"

        self.check_ignore_stage = check = QCheckBox("Ignore _stage_", self)
        check.checkStateChanged.connect(lambda: self.click_check(Checkboxes.IgnoreStage))
        check.setLayoutDirection(Qt.RightToLeft)
        check.setToolTip(tooltip_txt)
        layout_ignore_stage.addWidget(check)

        # Spacer
        spacer = QSpacerItem(0,30)
        self.rootLayout.addItem(spacer)

        # Apply
        layout_right = QHBoxLayout()
        layout_right.setAlignment(QtCore.Qt.AlignmentFlag.AlignRight)
        self.rootLayout.addLayout(layout_right)

        btn = QPushButton("Apply", self)
        btn.clicked.connect(self.click_apply)
        btn.setDefault(True)
        layout_right.addWidget(btn)

    def paintEvent(self, event):
        painter = QtGui.QPainter(self)

        size = self.size()
        t = inv_lerp(700, 1048, size.height())
        scale = int(lerp(600, 950, t))
        img = QPixmap(Path(backgrounds_path / "ag_bg_projSettings.png").as_posix())
        pixmap = img.scaled(QSize(scale*3, int(scale*1.09)))

        painter.drawPixmap(QPoint(size.width() - int(lerp(450, 683, t)*3.55), -22), pixmap)

    def click_delete_project(self):
        # "Are you sure you want to delete?" dialog appears first
        project_index = self.settings.active_project

        dlg = ProjectSettingsDeleteWindow()
        dlg.setText("Are you sure you want to delete \"" + self.settings.projects[project_index].project_name + "\"?")
        button = dlg.exec()

        if button == QMessageBox.Yes:
            # pop = remove at index
            self.settings.projects.pop(project_index)
            # User can delete all projects,
            # make a new one if they deleted them all
            if len(self.settings.projects) <= 0:
                self.settings.projects.append(ProjectSettings())
            self.settings.active_project = len(self.settings.projects) - 1
            self.enum_projects_wait_for_update = True

            log_flag("debug_check_enum_projects",
                "click_delete_project: Delete project, index is now " + str(self.settings.active_project), flags)
            self.set_data()

    def click_add_project(self):
        # Add a new project to list
        self.settings.projects.append(ProjectSettings())
        self.settings.active_project = len(self.settings.projects) - 1
        self.enum_projects_wait_for_update = True

        log_flag("debug_check_enum_projects", "click_add_project: Add project, index is now "
                             + str(self.settings.active_project), flags)
        self.set_data()

    def click_check(self, checkbox: Checkboxes):
        # Skip when self.settings is not initialized yet
        if self.checkboxes_wait_for_update:
            return

        value: bool = {
            checkbox.SeparateAudio: bool(self.check_separateAudio.isChecked()),
            checkbox.IgnoreStage: bool(self.check_ignore_stage.isChecked()),
            checkbox.IgnorePrefix: bool(self.check_ignore_prefix.isChecked())
        }.get(checkbox, False)

        log(self.settings.debug_flags.project_settings["debug_check_separate_audio"] and checkbox == checkbox.SeparateAudio,
            "SeparateAudio check is now " + str(value))

        selected_project = self.settings.projects[self.settings.active_project]

        match checkbox:
            case Checkboxes.SeparateAudio:
                if value == selected_project.separate_audio_files:
                    return
                selected_project.separate_audio_files = value

            case Checkboxes.IgnoreStage:
                if value == selected_project.folders_from_source_ignore_stage:
                    return
                selected_project.folders_from_source_ignore_stage = value

            case Checkboxes.IgnorePrefix:
                if value == selected_project.folders_from_source_ignore_prefix:
                    return
                selected_project.folders_from_source_ignore_prefix = value

        self.set_data()

    def click_apply(self):
        self.settings_on_disk = self.settings

        write_file(self.settings_on_disk)

        # Update UI text
        self.set_data()

        log_flag("debug_btn_apply", "le apply settings", flags)

    def path_select(self, source_path: Paths):

        project_index = self.settings.active_project
        # Figure out if there is a previously set path
        # If yes, open at that path
        # If no, open at .
        previous_path = ""
        match source_path:
            case Paths.Source:
                previous_path = self.settings.projects[project_index].asset_path_source
            case Paths.Destination:
                previous_path = self.settings.projects[project_index].asset_path_destination
            case Paths.Audio:
                previous_path = self.settings.projects[project_index].asset_path_audio
                log(True, "selecting dialog path for audio")
                # If empty, check if Destination path is empty
                if previous_path in ("Unset path", ""):
                    destination_path = self.settings.projects[project_index].asset_path_destination
                    # Open at Destination path if not empty
                    if destination_path not in ("Unset path", ""):
                        previous_path = destination_path

        path_dir = "." if previous_path in ("Unset path", "") else previous_path

        # Note: QtWidgets.QFileDialog() can get different formats of the selected path.
        selected_path: str = QtWidgets.QFileDialog().getExistingDirectory(self, str("Select folder"), path_dir, QFileDialog.ReadOnly)
        selected_path = clean_path(selected_path)
        log_flag("debug_btn_path_select", "path_select: le path is " + selected_path, flags)

        # Don't use selected_path if empty,
        # happens if user clicks "cancel" in the dialog
        if selected_path == "":
            return

        match source_path:
            case Paths.Source:
                self.settings.projects[project_index].asset_path_source = clean_path(selected_path)
            case Paths.Destination:
                self.settings.projects[project_index].asset_path_destination = clean_path(selected_path)
            case Paths.Audio:
                self.settings.projects[project_index].asset_path_audio = clean_path(selected_path)

        self.set_data()

    def path_changed(self, path: Paths):
        # Do not update when data changes are being made
        if self.wait_for_update:
            return

        selected_project = self.settings.projects[self.settings.active_project]

        match path:
            case Paths.Source:
                input_text = clean_path(self.text_input_path_source.text())
                if input_text != selected_project.asset_path_source:
                    selected_project.asset_path_source = input_text
            case Paths.Destination:
                input_text = clean_path(self.text_input_path_destination.text())
                if input_text != selected_project.asset_path_destination:
                    selected_project.asset_path_destination = input_text
            case Paths.Audio:
                input_text = clean_path(self.text_input_path_audio.text())
                if input_text != selected_project.asset_path_audio:
                    selected_project.asset_path_audio = input_text

    def select_project(self):
        # Do not update if we're in the middle of adding a project to the enum
        if self.enum_projects_wait_for_update:
            log_flag("debug_check_enum_projects", "Skipped updating enum_projects", flags)
            return

        current_index = self.enum_projects.currentIndex()
        settings_index = self.settings.active_project

        log_flag("debug_check_enum_projects", "select_project index: " + str(self.settings.active_project), flags)

        if settings_index is not current_index and current_index >= 0:
            self.text_input_project_name_wait_for_update = True
            self.enum_projects_wait_for_update = True
            self.settings.active_project = self.enum_projects.currentIndex()
            self.set_data()

    def text_input_project_name_changed(self):
        # Do not update if we're in the middle of changing the text
        if self.text_input_project_name_wait_for_update:
            log_flag("debug_check_enum_projects", "Skipped updating text_input_project_name", flags)
            return

        self.settings.projects[self.settings.active_project].project_name = self.text_input_project_name.text()

    def set_data(self):
        try:
            self.text_input_project_name_wait_for_update = True
            self.enum_projects_wait_for_update = True
            self.checkboxes_wait_for_update = True
            self.wait_for_update = True

            project_index = self.settings.active_project
            selected_project = self.settings.projects[project_index]

            self.setWindowTitle(selected_project.project_name + " project settings")

            project_names = list()
            for index in enumerate(self.settings.projects):
                project_names.append(self.settings.projects[index[0]].project_name)

            self.enum_projects.clear()
            self.enum_projects.addItems(project_names)
            self.enum_projects.setCurrentIndex(project_index)
            log_flag("debug_check_enum_projects", "set_data enum_projects index: " + str(project_index), flags)
            self.enum_projects_wait_for_update = False

            self.text_input_project_name.setText(selected_project.project_name)
            self.text_input_project_name_wait_for_update = False

            self.text_input_path_source.setText(selected_project.asset_path_source)
            self.text_input_path_destination.setText(selected_project.asset_path_destination)
            self.text_input_path_audio.setText(selected_project.asset_path_audio)

            self.text_input_path_audio.setEnabled(selected_project.separate_audio_files)
            self.btn_audio_path.setEnabled(selected_project.separate_audio_files)
            self.check_separateAudio.setChecked(selected_project.separate_audio_files)

            self.check_ignore_prefix.setChecked(selected_project.folders_from_source_ignore_prefix)
            self.check_ignore_stage.setChecked(selected_project.folders_from_source_ignore_stage)

            self.checkboxes_wait_for_update = False
            self.wait_for_update = False

        except Exception:
            import traceback
            import logging

            print("Failed to set data")
            logging.error(traceback.format_exc())
