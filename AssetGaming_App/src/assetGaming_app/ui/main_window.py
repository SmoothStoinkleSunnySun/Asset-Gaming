import copy
import traceback
from datetime import timedelta
from pathlib import Path

from PySide6 import QtCore, QtWidgets, QtGui
from PySide6.QtCore import QSize, QPoint, QTimer
from PySide6.QtGui import QPixmap, QAction, QIcon
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QSpacerItem, QComboBox, QTreeWidget, QTreeWidgetItem, \
    QAbstractItemView, QPushButton, QApplication, QTreeWidgetItemIterator

from assetGaming_app import version
from assetGaming_app.constants.tool import app_name, backgrounds_path, icons_path, app_icon_path
from assetGaming_app.data.exceptions import UnsetPath
from assetGaming_app.data.settings import FlagGroups

from assetGaming_app.lib import settings_io
from assetGaming_app.lib.settings_io import write_file
from assetGaming_app.lib.discover_assets import discover_assets
from assetGaming_app.lib.destination_import_asset import import_to_destination
from assetGaming_app.lib.folders_from_destination import folders_from_dest
from assetGaming_app.lib.folders_from_source import folders_from_source

from assetGaming_app.ui.asset_tree import AssetTree
from assetGaming_app.ui.debug_flags_settings_dialog import DebugFlagsSettingsWindow
from assetGaming_app.ui.project_settings_dialog import ProjectSettingsWindow

from assetGaming_common.utils.clean_path import clean_path
from assetGaming_app.utils.delayed_task import call_me_after
from assetGaming_app.utils.find_tree_item_children import find_children
from assetGaming_app.utils.lerp import lerp, inv_lerp
from assetGaming_app.utils.logging.log_exception import log_exception
from assetGaming_app.utils.logging.log_if_bool import log
from assetGaming_app.utils.logging.log_debug_flag import log_flag
from assetGaming_app.utils.logging.log_files import log_action


def reset_window(window: QWidget):
    """Reset position of main window in settings data."""
    center = app.primaryScreen().availableGeometry().center()

    window_size = (700, 700)
    settings_io.settings.window_size = window_size
    settings_io.settings.window_pos = center.x() - int(window_size[0] * 0.5), center.y() - int(window_size[1] * 0.5)
    set_window_size_pos(window)

def set_window_size_pos(window: QWidget):
    # Set window size and pos from settings
    window.resize(QSize(settings_io.settings.window_size[0], settings_io.settings.window_size[1]))
    window.move(QPoint(settings_io.settings.window_pos[0], settings_io.settings.window_pos[1]))


app: QApplication = QApplication()
flags: FlagGroups = FlagGroups.Main


class MainWindow(QWidget):
    assets: set[str] = set()
    selected_assets: set[str] = set()
    expanded_assets: set[str] = set()

    enum_projects_wait_for_update: bool = True
    listen_commands_timer: QTimer = QTimer()

    def __init__(self):
        super().__init__()

        self.do_discover_assets()

        set_window_size_pos(self)

        self.build_ui()

        self.set_data()

        self.build_timer()

    def build_ui(self):
        # Fonts
        font_bold = QtGui.QFont()
        font_bold.setBold(True)

        font_bigger = QtGui.QFont()
        font_bigger.setPointSize(14)

        # Window
        self.setWindowTitle(app_name)
        self.setWindowIcon(QPixmap(app_icon_path.as_posix()))
        # Set window to center of screen on fresh settings file
        if settings_io.new_file:
            reset_window(self)

        # Root
        self.root_layout = QVBoxLayout()
        self.setLayout(self.root_layout)

        # Top section
        layout = QHBoxLayout()
        layout.setAlignment(QtCore.Qt.AlignmentFlag.AlignLeft)
        self.root_layout.addLayout(layout)

        lbl = QLabel(f"Version: {version.__version__}", self)
        layout.addWidget(lbl)

        # Mr. Qt's spacer
        spacer = QSpacerItem(20, 20, QtWidgets.QSizePolicy.Policy.Expanding)
        layout.addItem(spacer)

        # Project picker
        lbl = QLabel("Selected project :", self)
        layout.addWidget(lbl)
        self.enum_projects = enum = QComboBox(self)
        enum.currentIndexChanged.connect(self.select_project)
        enum.setMinimumSize(135, 30)
        layout.addWidget(enum)

        # Status text
        layout = QHBoxLayout()
        layout.setAlignment(QtCore.Qt.AlignmentFlag.AlignLeft)
        self.root_layout.addLayout(layout)
        self.lbl_status = lbl = QLabel(self)
        lbl.setMinimumSize(20, 20)
        layout.addWidget(lbl)

        # Middle section
        layout = QHBoxLayout()
        self.root_layout.addLayout(layout)

        # Asset tree
        self.tree_assets = tree = AssetTree(self)
        tree.itemSelectionChanged.connect(self.select_tree_assets)
        tree.setHeaderLabel("Assets")
        # Let user select multiple items
        tree.setSelectionMode(QAbstractItemView.SelectionMode.MultiSelection)
        tree.setContextMenuPolicy(QtCore.Qt.ContextMenuPolicy.CustomContextMenu)
        tree.customContextMenuRequested.connect(self.tree_menu)
        layout.addWidget(tree)

        # Layout right of tree
        layout_right = QVBoxLayout()
        layout_right.setAlignment(QtCore.Qt.AlignmentFlag.AlignTop)
        layout.addLayout(layout_right)
        layout.setStretch(0, 87)
        layout.setStretch(1, 13)

        # Edit project settings button
        layout_edit_proj = QHBoxLayout()
        layout_edit_proj.setAlignment(QtCore.Qt.AlignmentFlag.AlignRight)
        layout_right.addLayout(layout_edit_proj)
        btn = QPushButton("Edit project settings", self)
        btn.clicked.connect(lambda x, b=btn.text(): log_action(f"Clicked {b}", spacing=True))
        btn.clicked.connect(self.click_edit_proj_settings)
        btn.setFixedSize(130, 30)
        tooltip_txt = "<p style='white-space:pre'>Set settings such as <i><b>Source</b></i> and <i><b>Destination</b></i> paths"
        btn.setToolTip(tooltip_txt)
        layout_edit_proj.addWidget(btn)

        # Edit debug flags button
        layout_edit_debug_flags = QHBoxLayout()
        layout_edit_debug_flags.setAlignment(QtCore.Qt.AlignmentFlag.AlignRight)
        layout_right.addLayout(layout_edit_debug_flags)
        btn = QPushButton("Edit debug flags", self)
        btn.clicked.connect(lambda x, b=btn.text(): log_action(f"Clicked {b}", spacing=True))
        btn.clicked.connect(self.click_edit_debug_flags)
        btn.setFixedSize(130, 30)
        tooltip_txt = "<p style='white-space:pre'>Set debug flags"
        btn.setToolTip(tooltip_txt)
        layout_edit_debug_flags.addWidget(btn)

        # Bottom section
        # todo cool tab thing here

        layout = QHBoxLayout()
        layout.setAlignment(QtCore.Qt.AlignmentFlag.AlignLeft)
        self.root_layout.addLayout(layout)

        # Import asset
        self.btn_asset_import_source = btn = QPushButton("Import asset(s)", self)
        btn.clicked.connect(lambda x, b=btn.text(): log_action(f"Clicked {b}", spacing=True))
        btn.clicked.connect(lambda: self.click_import(None))
        btn.setFixedHeight(30)
        tooltip_txt = "<p style='white-space:pre'>Import selected assets to Destination path<br><br> <i>e.g. Selecting <b>/Source_path/apple/mdl</b> asset will create<br>and copy it to <b>/Destination_path/apple/mdl</b></i>"
        btn.setToolTip(tooltip_txt)
        layout.addWidget(btn)

        # Refresh asset list
        btn = QPushButton(self)
        btn.clicked.connect(self.click_refresh)
        btn.setFocus()
        btn.setFont(font_bigger)
        btn.setFixedHeight(30)
        btn.setIcon(QtGui.QIcon(Path(icons_path / "ag_icon_refresh.png").as_posix()))
        tooltip_txt = "<p style='white-space:pre'>Refresh asset list based on folders in Source path<br><br> <i>e.g. <b>/Source_path/apple/mdl</b> asset will appear as <b>/apple/mdl</b></i>"
        btn.setToolTip(tooltip_txt)
        layout.addWidget(btn)

        # Space between Import asset and misc. buttons
        spacer = QSpacerItem(30, 0, QtWidgets.QSizePolicy.Policy.Fixed)
        layout.addItem(spacer)

        layout_btns = QtWidgets.QVBoxLayout()
        layout.addLayout(layout_btns)

        layout_btns_folders_from_source = QtWidgets.QHBoxLayout()
        layout_btns.addLayout(layout_btns_folders_from_source)
        layout_btns_folders_from_source.setStretch(0, 80)
        layout_btns_folders_from_source.setStretch(1, 20)

        # Create asset folders from files in Source path
        btn = QPushButton("Folders from files in Source", self)
        btn.clicked.connect(self.click_folders_from_source)
        tooltip_txt = "<p style='white-space:pre'>Create asset folders from files in Source path<br><br> <i>e.g. <b>/Source_path/eg_apple_mdl_publish.fbx</b> will create<br>and move the file to <b>/Source_path/apple/mdl/publish</b> folders</i>"
        btn.setToolTip(tooltip_txt)
        layout_btns_folders_from_source.addWidget(btn)

        # Create asset folders from files in Source path and import
        btn = QPushButton("and import", self)
        btn.clicked.connect(lambda: self.click_folders_from_source(True))
        tooltip_txt = "<p style='white-space:pre'>Create asset folders from files in Source path and <b>import to Destination</b><br><br> <i>e.g. <b>/Source_path/eg_apple_mdl_publish.fbx</b> will create<br>and move the file to <b>/Source_path/apple/mdl/publish</b> folders, then import the asset</i>"
        btn.setToolTip(tooltip_txt)
        layout_btns_folders_from_source.addWidget(btn)

        # Create folders from destination
        self.btn_folders_from_dest = btn = QPushButton("Folders from Destination", self)
        btn.clicked.connect(lambda x, b=btn.text(): log_action(f"Clicked {b}", spacing=True))
        btn.clicked.connect(self.click_folders_from_dest)
        tooltip_txt = "<p style='white-space:pre'>Create folders from folders in Destination<br><br> <i>e.g. <b>/Destination_path/apple/mdl</b> folders will create<br><b>/Source_path/apple/mdl/publish folders</b></i>"
        btn.setToolTip(tooltip_txt)
        layout.addWidget(btn)
        layout_btns.addWidget(btn)

    def paintEvent(self, event):
        painter = QtGui.QPainter(self)

        size = self.size()
        # 1048 is screen height
        # 700 is default height
        t = inv_lerp(700, 1048, size.height())
        scale = int(lerp(600, 950, t))
        img = QPixmap(Path(backgrounds_path / "ag_bg_main.png").as_posix())
        pixmap = img.scaled(QSize(scale, scale))

        painter.drawPixmap(QPoint(size.width() - int(lerp(450, 683, t)), 0), pixmap)

    def mousePressEvent(self, event):
        # Deselect items in tree when clicking outside its area
        if hasattr(self, "tree_assets"):
            tree: QTreeWidget = self.tree_assets
            if not tree.indexAt(event.pos()).isValid() and tree.itemAt(event.pos()) is None:
                tree.selectionModel().clear()

        super(MainWindow, self).mousePressEvent(event)

    def closeEvent(self, event):
        # Save window pos and size
        settings_io.settings.window_size = self.size().width(), self.size().height()
        settings_io.settings.window_pos = self.pos().x(), self.pos().y()
        write_file(settings_io.settings)

    def build_timer(self):
        # listen_for_commands + call timer
        self.listen_commands_timer.setInterval(1000)
        self.listen_commands_timer.start()

    def tree_menu(self, pos: QPoint):
        """Menu when right-clicking an asset tree item."""
        clicked_asset: QTreeWidgetItem | None = self.tree_assets.itemAt(pos)

        # Only make menus over tree items
        if clicked_asset is None:
            return

        def copy_absolute_path():

            item_path: str = clicked_asset.data(0, 1)

            # If no path stored in the clicked asset, reconstruct it from the tree
            if item_path in "":
                parent_item: QTreeWidgetItem | None = clicked_asset
                item_path = "/" + clicked_asset.text(0)

                while parent_item is not None:
                    parent_item = parent_item.parent()
                    if parent_item is not None:
                        item_path = "/" + parent_item.text(0) + item_path

            source_path: Path = Path(settings_io.settings.projects[settings_io.settings.active_project].asset_path_source)
            absolute_path: str = Path(source_path.as_posix() + item_path).as_posix()
            # File explorer and other file dialogs do not support posix, it must be backward slashes.
            absolute_path = clean_path(absolute_path, True)

            app.clipboard().setText(absolute_path)

        copy_action: QAction = QAction(QIcon(Path(icons_path / "ag_icon_copyPath.png").as_posix()), "Copy absolute path", self)
        copy_action.triggered.connect(copy_absolute_path)

        menu: QtWidgets.QMenu = QtWidgets.QMenu(self)
        menu.addAction(copy_action)
        menu.exec(self.tree_assets.mapToGlobal(pos))

    def status_set_text(self, text: str, disappear: bool = False, animate_dots: bool = False):
        """Let user know what this App is doing, e.g. longer operations like discover_assets() or set_data()."""
        # Make sure label and exists.
        if (not hasattr(self, "lbl_status")) or app is None:
            return

        def refresh_lbl_status():
            self.lbl_status.repaint()
            app.processEvents()

        self.lbl_status.setText(f"<i>{text}</i>")

        if disappear:
            call_me_after(self, lambda x="", s = self.lbl_status.text():
            self.lbl_status.setText(x if self.lbl_status.text() == s else self.lbl_status.text()),
                          duration=timedelta(seconds=1.5))

        # Animate '...' at the end of status text.
        if animate_dots:
            self.dots = 3

            def animate_dots(txt: str) -> str:
                if self.dots >= 3:
                    self.dots = 0
                    return txt[:-3]

                self.dots += 1
                return txt[:-4] + ".</i>"

            self.dots_timer = QtCore.QTimer(self)
            self.dots_timer.setInterval(1000)
            self.dots_timer.timeout.connect(lambda: self.lbl_status.setText(animate_dots(self.lbl_status.text())))
            self.dots_timer.timeout.connect(refresh_lbl_status)
            self.dots_timer.start()
        else:
            # Stop the animated dots
            if hasattr(self, "dots_timer"):
                self.dots_timer.stop()

        refresh_lbl_status()

    def click_folders_from_source(self, import_sorted: bool = False):
        log_action(f"Clicked Folders from Source", spacing=True)
        self.status_set_text("Creating folders from files in Source...", animate_dots=True)
        try:
            selected_project = settings_io.settings.projects[settings_io.settings.active_project]
            sorted_assets: list[str] = folders_from_source(selected_project.asset_path_source)

            self.status_set_text("Folders created from files in Source!" if len(sorted_assets) > 0 else "No asset folders created from files in Source", disappear=True)

            # Only update if assets were actually sorted
            if len(sorted_assets) > 0:
                # Import first, because it is faster and more important than asset discovery
                if import_sorted:
                    self.click_import(sorted_assets)

                self.do_discover_assets()
                self.set_data()

        except UnsetPath as e:
            self.status_set_text(f"Failed! {e}")
            log_exception(traceback.format_exc())


    def click_folders_from_dest(self):
        self.status_set_text("Creating folders from Destination...", animate_dots=True)
        try:
            selected_project = settings_io.settings.projects[settings_io.settings.active_project]
            folders_from_dest(selected_project.asset_path_source, selected_project.asset_path_destination)

            self.status_set_text("Folders created from Destination!", disappear=True)

        except UnsetPath as e:
            self.status_set_text(f"Failed! {e}")
            log_exception(traceback.format_exc())

        self.do_discover_assets()
        self.set_data()

    def select_project(self):

        # Do not update if we're in the middle of adding a project to the enum
        if self.enum_projects_wait_for_update:
            log_flag("debug_check_enum_projects", "Skipped updating enum_projects", flags)
            return

        log_flag("debug_check_enum_projects",f"select_project index: {str(settings_io.settings.active_project)}", flags)

        if settings_io.settings.active_project is not (current_index := self.enum_projects.currentIndex()) and current_index >= 0:
            self.enum_projects_wait_for_update = True
            settings_io.settings.active_project = current_index
            log_action(f"Changed project to '{settings_io.settings.projects[settings_io.settings.active_project].project_name}'")
            self.do_discover_assets()
            self.set_data()
            write_file(settings_io.settings)

    def click_import(self, sorted_assets: list[str] = None):

        self.status_set_text("Importing asset(s)...", animate_dots=True)

        def import_assets():

            # Import from sorted assets (folders from source and import)
            if sorted_assets is not None:
                if len(sorted_assets) > 0:
                    for asset in sorted_assets:
                        import_to_destination(asset)

            # Import from selected in tree
            else:
                selected_items: list[QTreeWidgetItem] = self.tree_assets.selectedItems()
                selected_assets: list[QTreeWidgetItem] = []

                for item in selected_items:
                    child_item: QTreeWidgetItem = find_children(item)
                    if child_item not in selected_assets:
                        selected_assets.append(child_item)

                if settings_io.settings.debug_flags.main["debug_selected_assets"]:
                    log(True, "Selected assets:")
                    for items in selected_assets:
                        print(items.data(0, 0) + ", " + items.data(0, 1))

                # Pass the second role that contains the asset path
                for asset in selected_assets:
                    import_to_destination(asset.data(0, 1))

        try:
            import_assets()
            self.status_set_text("Asset import finished!", disappear=True)

        except UnsetPath as e:
            self.status_set_text(f"Failed! {e}")
            log_exception(traceback.format_exc())

    def click_edit_proj_settings(self):
        dlg = ProjectSettingsWindow(copy.deepcopy(settings_io.settings), copy.deepcopy(settings_io.settings))
        dlg.set_data()
        dlg.exec()

        settings_io.set_settings(copy.deepcopy(dlg.settings_on_disk))
        self.enum_projects_wait_for_update = True
        self.set_data()

    def click_edit_debug_flags(self):
        dlg = DebugFlagsSettingsWindow(copy.deepcopy(settings_io.settings), copy.deepcopy(settings_io.settings))
        dlg.exec()

        settings_io.set_settings(copy.deepcopy(dlg.settings_on_disk))
        self.enum_projects_wait_for_update = True
        self.set_data()

    def click_refresh(self):
        log_action("Clicked Refresh", spacing=True)
        self.do_discover_assets()
        self.set_data()

    def select_tree_assets(self):
        # Disable import button when nothing is selected
        self.btn_asset_import_source.setEnabled(len(self.tree_assets.selectedItems()) > 0)

    def do_discover_assets(self):
        # discover_assets() will be called twice unless this is True
        self.enum_projects_wait_for_update = True
        self.status_set_text("Discovering assets...", animate_dots=True)

        if hasattr(self, "tree_assets"):
            # Save list of selected assets, to be reselected after rebuilding asset tree
            selected_items: list[QTreeWidgetItem] = self.tree_assets.selectedItems()
            selected_assets: list[QTreeWidgetItem] = []

            for item in selected_items:
                child_item: QTreeWidgetItem = find_children(item)
                if child_item not in selected_assets:
                    selected_assets.append(child_item)

            selected_assets_paths: set[str] = set()
            for asset in selected_assets:
                selected_assets_paths.add(asset.data(0, 1))

            self.selected_assets: set[str] = selected_assets_paths

            expanded_assets_paths: set[str] = set()
            # Use the count of slashes to determine if this is a child of an unexpanded item,
            # if yes, don't record it as expanded
            skipped_slashes: int = -1
            iterator: QTreeWidgetItemIterator = QTreeWidgetItemIterator(self.tree_assets)
            while asset := iterator.value():
                if skipped_slashes > 1:
                    # Skip this child of an unexpanded item
                    if asset.data(0, 1).count("/") >= skipped_slashes:
                        iterator += 1
                        continue
                    # This asset is not a child of an unexpanded item, reset skipped_slashes
                    else:
                        skipped_slashes = -1

                if asset.isExpanded():
                    expanded_assets_paths.add(asset.data(0, 1))
                else:
                    # Skip all child items, which may be expanded.
                    # Child items are any assets with more slashes than this one.
                    skipped_slashes = asset.data(0, 1).count("/") + 1

                iterator += 1

            self.expanded_assets: set[str] = expanded_assets_paths

        self.assets = discover_assets()

        self.status_set_text("Asset discovery finished!", disappear=True)

    def set_data(self):
        project_index = settings_io.settings.active_project

        # Projects enum
        project_names = list()
        for index in enumerate(settings_io.settings.projects):
            project_names.append(settings_io.settings.projects[index[0]].project_name)

        self.enum_projects.clear()
        self.enum_projects.addItems(project_names)
        self.enum_projects.setCurrentIndex(project_index)
        self.enum_projects_wait_for_update = False

        # Assets tree
        self.tree_assets.clear()

        # Format list of assets into a dict tree
        assets_items: dict[str, dict | None] = {}
        for asset in self.assets:
            current: dict = assets_items
            split: list[str] = asset.split("/")

            this_item_path: str = ""

            for split_index, level in enumerate(split):
                # asset.split("/") creates an empty entry at index 0, so we skip it
                if level == "":
                    continue

                this_item_path += f"/{level}"
                current.setdefault(this_item_path, {})

                current = current[this_item_path]

        # Format assets dict into the tree widget
        def build_tree(data: dict[str, dict | None] = None, parent: QTreeWidget | QTreeWidgetItem = None):

            def expand_parents(item_parent: QTreeWidgetItem | None):
                while item_parent is not None:
                    item_parent.setExpanded(True)
                    item_parent = item_parent.parent()

            if parent is None or data is None:
                return

            # Iterate over entire dict
            # All parent items get the same data as their childest asset
            for key, value in data.items():
                item = QTreeWidgetItem(parent)
                # Asset name e.g. audio
                item.setText(0, key.split("/")[-1])
                item.setExpanded(False)
                # Asset path e.g. UI/juice/audio
                item.setData(0, 1, key)

                if key in self.selected_assets:
                    item.setSelected(True)
                    expand_parents(item.parent())

                elif key in self.expanded_assets:
                    item.setExpanded(True)
                    expand_parents(item.parent())

                if value:
                    # Continue for children
                    build_tree(data=value, parent=item)

        build_tree(data=assets_items, parent=self.tree_assets)

        # Sort alphabetically
        self.tree_assets.sortItems(0, QtCore.Qt.AscendingOrder)

        # Saving and setting the scroll bar position is inconsistent,
        # so scrolling to the last selected item is next best.
        if self.tree_assets.selectedItems() is not None and len(self.tree_assets.selectedItems()) > 0:
            self.tree_assets.scrollToItem(self.tree_assets.selectedItems()[-1])

        # Disable import button when nothing is selected
        self.btn_asset_import_source.setEnabled(len(self.tree_assets.selectedItems()) > 0)


main_window_ref: MainWindow = MainWindow()
