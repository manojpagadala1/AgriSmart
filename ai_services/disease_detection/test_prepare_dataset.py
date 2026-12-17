import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

from prepare_dataset import export_plantvillage


class PreparePlantVillageTests(unittest.TestCase):
    def test_exports_official_splits_into_imagefolder_layout(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            archive_path = root / "plantvillage.zip"
            train_split = root / "color_train.txt"
            test_split = root / "color_test.txt"
            train_relative = "raw/color/Tomato___healthy/leaf-train.jpg"
            test_relative = "raw/color/Tomato___Early_blight/leaf-test.jpg"

            with ZipFile(archive_path, "w") as archive:
                archive.writestr(f"PlantVillage/{train_relative}", b"training image")
                archive.writestr(f"PlantVillage/{test_relative}", b"validation image")
            train_split.write_text(train_relative + "\n", encoding="utf-8")
            test_split.write_text(test_relative + "\n", encoding="utf-8")

            with patch(
                "prepare_dataset.hf_hub_download",
                side_effect=[str(archive_path), str(train_split), str(test_split)],
            ):
                output_dir = root / "export"
                export_plantvillage(output_dir)

            self.assertEqual(
                (output_dir / "train" / "Tomato___healthy" / "leaf-train.jpg").read_bytes(),
                b"training image",
            )
            self.assertEqual(
                (output_dir / "val" / "Tomato___Early_blight" / "leaf-test.jpg").read_bytes(),
                b"validation image",
            )
            self.assertTrue((output_dir / "SOURCE.txt").is_file())

    def test_refuses_to_export_over_existing_data(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            output_dir = Path(temp_dir)
            (output_dir / "keep.txt").write_text("existing", encoding="utf-8")

            with self.assertRaises(FileExistsError):
                export_plantvillage(output_dir)


if __name__ == "__main__":
    unittest.main()
