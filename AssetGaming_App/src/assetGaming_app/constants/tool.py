import sys
from pathlib import Path

app_name: str = "Asset Gaming"
# Used for the executable "app description"
app_description_name: str = "Asset Gaming App"
app_description: str = "Import assets into game engines quickly."

# Folder where .exe is
executable_path: str = Path(sys.argv[0]).parents[0].as_posix()
# Where packed files like images are, usually Temp folder
app_path: str = Path(__file__).parents[1].as_posix()

# Filenames
settings_file_name: str = r"assetGaming_settings.json"

# Paths
constants_path: Path = Path(app_path + "/constants/")
app_icon_path: Path = Path(app_path + "/icon/ag_icon_app.ico")
icons_path: Path = Path(app_path + "/ui/img/icon/")
backgrounds_path: Path = Path(app_path + "/ui/img/bg/")


# Renamed types
settingsId: str = "\"assetGaming_app.data.settings."

renamed_types: dict[str, str] = {"\"settingsData.": settingsId,
                                 "\"settings_data.": settingsId,
                                 "\"debug_flags_data.": settingsId,
                                 "\"data.settings.": settingsId,
                                 "\"asset_path_unity\":": "\"asset_path_destination\":",
                                 "\"unity_import_asset\":": "\"import_to_destination\":",
                                 "\"asset_path_drive\":": "\"asset_path_source\":"}
