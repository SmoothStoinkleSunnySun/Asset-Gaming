from assetGaming_app.data.settings import DebugFlagData

f_main: dict[str, DebugFlagData] = {
        "debug_flag_fails": DebugFlagData(
            default=True,
            tooltip_text="Log failed debug flag retrievals"),
        "debug_check_enum_projects" : DebugFlagData(
            tooltip_text="Log when the \"Select project\" dropdown skips an update."),
         "debug_selected_assets" : DebugFlagData(
             tooltip_text="On import, log assets selected in the asset tree."),
         "debug_process_args" : DebugFlagData(
             tooltip_text="<p style='white-space:pre'>Log when commandline arguments are processed,<br> and which are found."),
         "debug_external_commands" : DebugFlagData(
             tooltip_text="<p style='white-space:pre'>Log when commandline arguments from external sources<br><i>(e.g. other tools with Asset Gaming implementation)</i> are processed,<br>and which are found."),
         "debug_asset_discovery_paths" : DebugFlagData(
             default=True,
             tooltip_text="Log found asset paths."),
         "debug_asset_discovery_assets" : DebugFlagData(
             default=True,
             tooltip_text="Log found asset names.")
    }

f_folders_from_dest: dict[str, DebugFlagData] = {
        "debug_unset_path": DebugFlagData(
            default=True,
            tooltip_text="Log when a path is unset.")
    }

f_folders_from_source: dict[str, DebugFlagData] = {
        "debug_substrings": DebugFlagData(
            tooltip_text="<p style='white-space:pre'>Log the substrings found in a filename.<br><i>e.g. ag_ui_button_mdl_publish.fbx has the substrings ag, ui, button, mdl, publish</i>"),
        "debug_found_publish_dir": DebugFlagData(
            tooltip_text="<p style='white-space:pre'>If a publish folder path is found, log it.<br><i>e.g. Assets\\floor\\publish</i>"),
        "debug_unset_path": DebugFlagData(
            default=True,
            tooltip_text="Log when a path is unset."),
        "debug_folders_created": DebugFlagData(
            default=True,
            tooltip_text="Log which asset folders are created.")
    }

f_import_to_destination: dict[str, DebugFlagData] = {
        "debug_script_actions": DebugFlagData(
            default=True,
            tooltip_text=""),
        "debug_asset_imported": DebugFlagData(
            default=True,
            tooltip_text="Log when an asset is imported."),
        "debug_asset_path": DebugFlagData(
            tooltip_text="Log the asset's path."),
        "debug_paths_source_dest": DebugFlagData(
            tooltip_text="Log the asset's Source and Destination paths."),
        "debug_source_publish_folder": DebugFlagData(
            tooltip_text="Log the asset's publish folder path in Source."),
        "debug_archive_folder_skip": DebugFlagData(
            tooltip_text="Log when the import loops skips an iteration due to an _archive folder."),
        "debug_paths_audio": DebugFlagData(
            tooltip_text="Log issues with the Audio path."),
        "debug_audio_file": DebugFlagData(
            tooltip_text="Log audio file validation."),
        "debug_folders_created": DebugFlagData(
            default=True,
            tooltip_text="Log which asset folders are created.")
    }

f_project_settings: dict[str, DebugFlagData] = {
        "debug_check_enum_projects": DebugFlagData(
            tooltip_text="Log when the \"Select project\" dropdown skips an update."),
        "debug_btn_apply": DebugFlagData(
            default=True,
            tooltip_text="Log settings are applied."),
        "debug_btn_path_select": DebugFlagData(
            default=True,
            tooltip_text="Log the path, when selected."),
        "debug_check_separate_audio": DebugFlagData(
            tooltip_text="Log the value of the Separate Audio checkbox when checked on/off."),
    }
