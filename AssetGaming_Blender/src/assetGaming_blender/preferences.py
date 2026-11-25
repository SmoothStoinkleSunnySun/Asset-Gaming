import bpy
from bpy.props import BoolProperty

from ..assetGaming_blender import export_menu


class Preferences(bpy.types.AddonPreferences):
    """Addon preferences."""
    # The preferences are stored at "bl_ext.repositoryName.AssetGaming_Blender",
    # due to how this addon is structured to also include assetGaming_common.
    #
    # __package__ outputs "bl_ext.repositoryName.AssetGaming_Blender.assetGaming_blender"
    # so ".assetGaming_blender" has to be removed from it.
    bl_idname = __package__[:-len(".assetGaming_blender")]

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
    return bpy.context.preferences.addons.get(Preferences.bl_idname).preferences
