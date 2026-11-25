import pyinstaller_versionfile

from assetGaming_app import version
from assetGaming_app.constants.tool import app_name, app_description_name


def create_version_file():
    pyinstaller_versionfile.create_versionfile(
        output_file="version_file.txt",
        version=version.__version__,
        file_description=app_description_name,
        internal_name=app_name,
        product_name=app_name
    )
