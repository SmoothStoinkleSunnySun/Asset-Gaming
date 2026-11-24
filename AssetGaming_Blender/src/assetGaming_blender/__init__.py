from assetGaming_blender.preferences import Preferences, prefs

bl_info = {
    "name" : "Asset Gaming Blender",
    "author" : "Twinkle SunnySun",
    "description" : "Blender integration for Asset Gaming.",
    "blender" : (5, 2, 0),
    "version" : (0, 4, 0),
    "location" : "View3D > Object > Asset Gaming Export",
    "warning": "",
    "doc_url": r"https://docs.google.com/document/d/1VG7c7i8idj3KWV0YW6xIYqK0R1HKUB7Ko_1XPqmXKjg/",
    "tracker_url": "",
    "category" : "Object"
}


import bpy

from assetGaming_blender.export_menu import ASSETGAMING_MT_export
from assetGaming_blender.export_sort_import import ASSETGAMING_OT_export_sort_import

def register():
    bpy.utils.register_class(ASSETGAMING_OT_export_sort_import)
    bpy.utils.register_class(Preferences)

    # Add/remove buttons based on preferences
    if prefs().add_buttons:
        print("registered buttons from init!!!!")
        export_menu.register()

def unregister():
    bpy.utils.unregister_class(ASSETGAMING_OT_export_sort_import)
    bpy.utils.unregister_class(Preferences)

    if prefs().add_buttons:
        export_menu.unregister()
