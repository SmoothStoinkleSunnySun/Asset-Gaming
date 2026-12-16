from pathlib import Path
import zipfile
from zipfile import ZipFile

from assetGaming_app import version
from scripts.cli.make_cli_build import make_cli_build
from scripts.ui.make_ui_build import make_ui_build
from scripts.utils.increment_build_version import increment_build_version


def make_release_files():
    """
    Make builds for CLI & UI,
    then put them into .zip folders and name them.
    """

    dist_path: Path = Path(__file__).parents[2] / "dist"
    release_path: Path = dist_path / "for_release"
    release_path.mkdir(exist_ok=True)

    increment_build_version()

    # CLI build
    make_cli_build(skip_increment=True)

    # CLI zip
    with ZipFile(Path(release_path / f"AssetGaming_cli_{version.__version__}.zip").as_posix(), "w",
                 zipfile.ZIP_DEFLATED) as file:
        file_path: Path = Path(dist_path / "Asset Gaming cli.exe")
        file.write(filename=file_path.as_posix(), arcname=file_path.name)

    print(f"\nFinished making CLI zip file!")

    # UI build
    make_ui_build(skip_increment=True)

    # UI zip
    with ZipFile(Path(release_path / f"AssetGaming_{version.__version__}.zip").as_posix(), "w", zipfile.ZIP_DEFLATED) as file:
        file_path: Path = Path(dist_path / "Asset Gaming.exe")
        file.write(filename=file_path.as_posix(), arcname=file_path.name)

    print(f"\nFinished making UI zip file!")

if __name__ == "__main__":
    make_release_files()
