import bpy
from bpy.props import BoolProperty

from assetGaming_blender import export_menu


class Preferences(bpy.types.AddonPreferences):
    """Addon preferences."""
    bl_idname = __package__

    def add_buttons_toggle(self, context):
        if self.add_buttons:
            export_menu.register()
        else:
            export_menu.unregister()

    add_buttons: BoolProperty(
        name="Add Export Menus",
        description="Add button to outliner menu.",
        default=True,
        update=add_buttons_toggle)

    def draw(self, context):
        layout = self.layout
        col = layout.row().column(align=True)
        col.prop(self, "add_buttons")

def prefs():
    return bpy.context.preferences.addons[__package__].preferences
