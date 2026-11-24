import bpy

from assetGaming_common.lib.write_command_for_app import write_command_for_app


class ASSETGAMING_OT_export_sort_import(bpy.types.Operator):
    """Export selected, then sort and import with Asset Gaming."""
    bl_idname: str = "assetgaming.export_sort_import"
    bl_label: str = "Export selected, then sort and import with Asset Gaming."

    def execute(self, context):
        # todo: warning if you do not have the specific batch exporter installed
        # Batch export
        bpy.ops.export_mesh.batch()

        write_command_for_app("--folders_source_import")

        self.report({"INFO"}, "export_sort_import: Exported!")

        return {"FINISHED"}
