import bpy

from assetGaming_common.lib.write_command_for_app import write_command_for_app


class ASSETGAMING_OT_export_sort_import(bpy.types.Operator):
    """Export selected, then sort and import with Asset Gaming."""
    bl_idname: str = "assetgaming.export_sort_import"
    bl_label: str = "Export selected, then sort and import with Asset Gaming."

    def execute(self, context):
        try:
            # Batch export
            bpy.ops.export_mesh.batch()
        except AttributeError:
            self.report({"ERROR"}, "AssetGaming_Blender requires SuperDuperBatchExporter addon to do batch exporting!")

        write_command_for_app("--folders_source_import")

        self.report({"INFO"}, "Asset Gaming Export: Exported!")

        return {"FINISHED"}
