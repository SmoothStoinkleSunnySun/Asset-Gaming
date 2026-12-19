"""
Install AssetGaming_Maya in Maya's preferences (e.g. /Documents/maya/2027/prefs/) and add a button in the current shelf for it.
"""
__version__ = "0.5.0"
__author__ = "Twinkle SunnySun"

from pathlib import Path
from shutil import copytree

import maya.cmds as cmds
import maya.mel as mel

from assetGaming_common.utils.clean_path import clean_path

# For prints
script_name: str = "AssetGaming_Maya:"

def onMayaDroppedPythonFile(*args):

    # Get path to "prefs" folder
    # e.g. C:/Users/USER/Documents/maya/VERSION/prefs/
    prefs_folder: Path = Path(cmds.internalVar(userPrefDir=True))
    if prefs_folder is None or "":
        cmds.error(f"{script_name} Couldn't get path to user preferences folder!")
        return

    # e.g. "C:\Users\USER\MayaModuleTest\AssetGaming_Maya"
    drag_script_path: Path = Path(clean_path(Path(__file__).parents[1], True))

    # Copy scripts & icons to prefs folder
    copytree(Path(drag_script_path / "assetGaming_maya").as_posix(),Path(prefs_folder).as_posix(), dirs_exist_ok=True)

    # Add script as a button to the active shelf
    mod_name: str = r"AssetGaming_Maya"

    current_shelf = mel.eval("string $currentShelf = `tabLayout -query -selectTab $gShelfTopLevel`;")
    cmds.setParent(current_shelf)
    cmds.shelfButton(command=f"__version__ = \"{__version__}\"\n__author__ = \"{__author__}\"\n\ndef ag_export():\n   try:\n     import assetGaming_maya.export_sort_import as ag\n     ag.export_sort_import()\n   except ModuleNotFoundError:\n      cmds.error(\"{mod_name}: Module not installed. Please reinstall AssetGaming_Maya!\")\n\nag_export()\n",
                     ann="Batch export, then in Asset Gaming: Sort from Source and import.",
                     label="AssetGaming Export",
                     image="ag_icon_maya.png",
                     sourceType="python",
                     iol="AG Export",
                     overlayLabelColor=(1, 1, 1),
                     overlayLabelBackColor=(0.118, 0.118, 0.118, 1))

    # Load gameFbxExporter plugin, turn on Auto Load
    plugin_name: str = "gameFbxExporter.mll"
    cmds.loadPlugin(plugin_name,
                quiet=True,
                addCallback=lambda x: cmds.pluginInfo(plugin_name, edit=True, autoload=True))
