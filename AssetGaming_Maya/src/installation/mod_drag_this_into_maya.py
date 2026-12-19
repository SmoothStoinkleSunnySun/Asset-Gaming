"""
Install AssetGaming_Maya module and add a button in the current shelf for it.
"""
__version__ = "0.5.0"
__author__ = "Twinkle SunnySun"

from pathlib import Path

import maya.cmds as cmds
import maya.mel as mel

import os

from assetGaming_common.utils.clean_path import clean_path

# For prints
script_name: str = "AssetGaming_Maya:"

def onMayaDroppedPythonFile(*args):

    app_path: str = os.getenv("MAYA_MODULE_PATH")
    if app_path is None or "":
        cmds.error(f"{script_name} Environment variable 'MAYA_MODULE_PATH' is missing!")
        return
    env_paths: list[str] = app_path.split(";")

    # e.g. "C:/Users/USER/Documents/maya/modules"
    mod_dir_path: Path = Path()
    mod_path_required: str = "/Documents/maya/modules"

    for p in env_paths:
        if p.endswith(mod_path_required):
            mod_dir_path = Path(p)

    if mod_dir_path is None or "":
        cmds.error(f"{script_name} 'MAYA_MODULE_PATH' ending with '/Documents/maya/modules' is missing!")
        return

    # e.g. "C:\Users\USER\MayaModuleTest\AssetGaming_Maya"
    drag_script_path: str = clean_path(Path(__file__).parents[1], True)

    mod_name: str = r"AssetGaming_Maya"
    # e.g. + AssetGaming_Maya 0.4.0 C:\Users\USER\AssetGaming_Maya_0.4.0\assetGaming_maya
    mod_txt: str = f"+ {mod_name} {__version__} {drag_script_path}\\assetGaming_maya"
    mod_file_path: Path = mod_dir_path / f"{mod_name}.mod"

    # Make /modules directory if "C:/Users/USER/Documents/maya" exists
    if (not mod_dir_path.exists()) and (Path(mod_dir_path.as_posix().replace("/modules", "")).exists()):
        mod_dir_path.mkdir(parents=True, exist_ok=True)
        print(f"{script_name} Made modules folder at '{mod_dir_path}' because 'C:/Users/USER/Documents/maya' exists.")

    # Check "mod_file_path" path is valid
    if (not mod_dir_path.exists()) or (mod_path_required not in mod_dir_path.as_posix()):
        cmds.error(f"{script_name} Path '{mod_dir_path}' is missing or does not have '{mod_path_required}'!")
        return

    # Write .mod file
    with open(mod_file_path, "w") as moduleFile:
        output = mod_txt
        moduleFile.write(output)

    print(f"{script_name} Wrote .mod file to '{mod_file_path}'.")

    # Add script as a button to the active shelf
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

    # Ask user to restart Maya
    cmds.confirmDialog(title=f"{mod_name} installation", message=f"{mod_name} installed,<br>please <b>restart Maya</b> to use it!", button=["Ok"], defaultButton="Ok")
