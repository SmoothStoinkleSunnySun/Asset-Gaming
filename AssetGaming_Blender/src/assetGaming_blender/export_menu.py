import bpy


class ASSETGAMING_MT_export(bpy.types.Operator):
    bl_idname: str = "ASSETGAMING_MT_export"
    bl_label: str = "Asset Gaming Export"

    @classmethod
    def poll(cls, context):
        return context.collection is not None

    def draw_menu(self, context):
        layout = self.layout
        layout.separator()
        layout.operator(
            "assetgaming.export_sort_import",
            text=ASSETGAMING_MT_export.bl_label,
            icon="EXPORT"
        )
        layout.separator()

def register():
    bpy.types.OUTLINER_MT_collection.append(ASSETGAMING_MT_export.draw_menu)
    bpy.types.OUTLINER_MT_object.append(ASSETGAMING_MT_export.draw_menu)
    bpy.types.VIEW3D_MT_object.append(ASSETGAMING_MT_export.draw_menu)

def unregister():
    bpy.types.OUTLINER_MT_collection.remove(ASSETGAMING_MT_export.draw_menu)
    bpy.types.OUTLINER_MT_object.remove(ASSETGAMING_MT_export.draw_menu)
    bpy.types.VIEW3D_MT_object.remove(ASSETGAMING_MT_export.draw_menu)
