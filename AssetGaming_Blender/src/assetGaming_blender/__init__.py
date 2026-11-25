import bpy
import addon_utils
from .preferences import Preferences, prefs
from .export_menu import ASSETGAMING_MT_export
from .export_sort_import import ASSETGAMING_OT_export_sort_import


def register():
    bpy.utils.register_class(ASSETGAMING_OT_export_sort_import)
    bpy.utils.register_class(Preferences)

    # Add/remove buttons based on preferences
    if prefs().add_buttons:
        export_menu.register()

    # export_sort_import calls SuperDuperBatchExporter's bpy.ops.export_mesh.batch(),
    # so it must be installed
    is_enabled, is_loaded = addon_utils.check("SuperDuperBatchExporter")
    if not is_enabled:
        raise Exception("AssetGaming_Blender requires SuperDuperBatchExporter addon to do batch exporting!")

def unregister():
    bpy.utils.unregister_class(ASSETGAMING_OT_export_sort_import)
    bpy.utils.unregister_class(Preferences)

    if prefs().add_buttons:
        export_menu.unregister()
