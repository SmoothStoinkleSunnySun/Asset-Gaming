# Move up 2 folders because we run this from /scripts/ui, so that version_file is output to /scripts/ui
Set-Location ..\
Set-Location ..\
(Get-Item .).FullName
pyinstaller ./src/assetGaming_app/ui/run_ui.py --onefile --icon="./src/assetGaming_app/icon/ag_icon_app.ico" --name "Asset Gaming" --version-file "./scripts/ui/version_file.txt" --add-data "./src/assetGaming_app/icon:/assetGaming_app/icon" --add-data "./src/assetGaming_app/ui/img:/assetGaming_app/ui/img" --add-data "./src/assetGaming_app/constants/*.txt:/assetGaming_app/constants/"
