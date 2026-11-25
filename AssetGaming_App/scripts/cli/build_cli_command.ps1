# Move up 2 folders because we run this from /scripts/cli, so that version_file is output to /scripts/cli
Set-Location ..\
Set-Location ..\
(Get-Item .).FullName
pyinstaller ./src/assetGaming_app/cli/run_cli.py --onefile --icon="./src/assetGaming_app/icon/ag_icon_app.ico" --name "Asset Gaming cli" --version-file "./scripts/cli/version_file.txt" --add-data "./src/assetGaming_app/constants/*.txt:/assetGaming_app/constants/"
