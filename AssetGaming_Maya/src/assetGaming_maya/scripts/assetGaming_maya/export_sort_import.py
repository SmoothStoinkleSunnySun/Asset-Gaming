"""
Batch export with gameFbxExporter plugin, then in Asset Gaming: Sort from Source and import.
"""
__author__ = "Twinkle SunnySun"

import maya.mel as mel
import maya.cmds as cmds

from assetGaming_common.lib.write_command_for_app import write_command_for_app

# For prints
script_name: str = "AssetGaming_Maya:"


def export_sort_import():

    try:
        # Batch export
        # Check gameFbxExporter is loaded
        plugin_name: str = "gameFbxExporter.mll"
        if not cmds.pluginInfo(plugin_name, q=True, loaded=True):
            cmds.error(f"{script_name} {plugin_name} is not loaded!\nHOW TO LOAD '{plugin_name}':\n1. Go to Windows -> Settings/Preferences -> Plug-in Manager\n2. Search for '{plugin_name.replace(".mll", "")}'\n3. To the right of '{plugin_name}': Check both 'Loaded' and 'Auto load'")
            return

        # Run batch exporter
        mel.eval("gameFbxExporter;")
        mel.eval("gameExp_DoExport;")

        # Close window when batch exporter is finished
        window_name: str = "gameExporterWindow"
        if cmds.window(window_name, exists=True):
            cmds.deleteUI(window_name)

        write_command_for_app("--folders_source_import")

        print(f"{script_name} Exported!")

    except Exception:
        import traceback
        import logging

        logging.error(traceback.format_exc())
        cmds.error(f"{script_name} Failed to export")

if __name__ == "__main__":
    export_sort_import()
    cmds.repeatLast(pythonCommand=True, addCommand=f"export_sort_import()")
