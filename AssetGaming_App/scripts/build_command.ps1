# Move up a folder because we run this from \build_stuff, so that version_file is output to \build_stuff
Set-Location ..\
(Get-Item .).FullName
pyinstaller ./src/assetGaming_app/main.py --onefile --icon="./src/assetGaming_app/ui/img/icon/ag_icon_app.ico" --name "Asset Gaming" --version-file "./scripts/version_file.txt" --add-data "./src/assetGaming_app/ui/img:/assetGaming_app/ui/img" --add-data "./src/assetGaming_app/constants/*.txt:/assetGaming_app/constants/"
