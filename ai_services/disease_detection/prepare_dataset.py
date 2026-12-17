"""Download PlantVillage and export its color split for the training script."""
import argparse
from pathlib import PurePosixPath
from pathlib import Path
from shutil import copyfileobj
from zipfile import ZipFile

from huggingface_hub import hf_hub_download

BASE_DIR = Path(__file__).resolve().parent
REPO_ID = "mohanty/PlantVillage"


def export_plantvillage(data_dir: Path) -> None:
    if data_dir.exists() and any(data_dir.iterdir()):
        raise FileExistsError(f"Dataset output directory is not empty: {data_dir}")

    archive_path = hf_hub_download(
        repo_id=REPO_ID,
        filename="data.zip",
        repo_type="dataset",
    )
    split_files = {
        "train": hf_hub_download(
            repo_id=REPO_ID,
            filename="splits/color_train.txt",
            repo_type="dataset",
        ),
        "val": hf_hub_download(
            repo_id=REPO_ID,
            filename="splits/color_test.txt",
            repo_type="dataset",
        ),
    }
    data_dir.mkdir(parents=True, exist_ok=True)

    with ZipFile(archive_path) as archive:
        archive_names = {}
        for name in archive.namelist():
            normalized_name = name.replace("\\", "/")
            archive_names[normalized_name] = name
            marker = normalized_name.find("raw/color/")
            if marker >= 0:
                archive_names.setdefault(normalized_name[marker:], name)

        for target_split, split_file in split_files.items():
            lines = Path(split_file).read_text(encoding="utf-8").splitlines()
            for index, relative_path in enumerate(filter(None, lines)):
                source_path = PurePosixPath(relative_path)
                if len(source_path.parts) < 4 or source_path.parts[:2] != ("raw", "color"):
                    raise ValueError(f"Unexpected PlantVillage image path: {relative_path}")

                member_name = archive_names.get(relative_path)
                if member_name is None:
                    raise FileNotFoundError(f"Image is missing from PlantVillage archive: {relative_path}")

                image_path = data_dir / target_split / source_path.parts[2] / source_path.name
                image_path.parent.mkdir(parents=True, exist_ok=True)
                with archive.open(member_name) as source, image_path.open("wb") as target:
                    copyfileobj(source, target)

            print(f"Exported {len(lines)} images to {target_split}/")

    (data_dir / "SOURCE.txt").write_text(
        "PlantVillage dataset by Mohanty, Hughes, and Salathe (2016).\n"
        "Hugging Face dataset: https://huggingface.co/datasets/mohanty/PlantVillage\n"
        "License: CC-BY-SA-3.0. Preserve attribution when redistributing.\n",
        encoding="utf-8",
    )
    print(f"Dataset ready at {data_dir}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=BASE_DIR / "data" / "plantvillage",
    )
    args = parser.parse_args()
    export_plantvillage(args.data_dir)
