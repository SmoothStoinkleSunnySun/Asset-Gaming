from pathlib import Path

import pyinstaller_versionfile

from assetGaming_app import version
from assetGaming_app.constants.tool import app_name, app_description_name


def create_version_file(output_path: Path):
    pyinstaller_versionfile.create_versionfile(
        output_file=Path(output_path / "version_file.txt").as_posix(),
        version=version.__version__,
        file_description=app_description_name,
        internal_name=app_name,
        product_name=app_name
    )
