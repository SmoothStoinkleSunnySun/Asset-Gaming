import tomllib
import zipfile
from pathlib import Path
from zipfile import ZipFile

from scripts.make_distribution import make_distribution


def make_release_files():
    """Make distribution, then zip and name it."""

    # Make distribution
    make_distribution()

    dist_path: Path = Path(__file__).parents[1] / "dist"
    release_path: Path = dist_path / "for_release"
    release_path.mkdir(exist_ok=True)

    # List of file paths in /scripts
    file_paths: list[Path] = [f for f in Path(dist_path).glob("**/*") if f.is_file() and not f.as_posix().__contains__(release_path.name)]

    # For getting version number
    blender_manifest_data: dict = {}
    with open(Path(Path(__file__).parents[1] / "src/blender_manifest.toml").as_posix(), "rb") as f:
        blender_manifest_data = tomllib.load(f)

    # zip
    with ZipFile(Path(release_path / f"AssetGaming_Blender_{blender_manifest_data["version"]}.zip").as_posix(),"w",
                 zipfile.ZIP_DEFLATED) as file:
        for path in file_paths:
            # Filename is source file path,
            # arcname is destination file path with all its folders relative to the .zip folder
            file.write(filename=path.as_posix(), arcname=path.relative_to(dist_path).as_posix())

    print(f"\nFinished making zip file!")

if __name__ == "__main__":
    make_release_files()
