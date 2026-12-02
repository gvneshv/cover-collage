import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

import make_wallpaper


class WallpaperTests(unittest.TestCase):
    def test_cover_files_are_sorted(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            covers_dir = Path(temp_dir)
            (covers_dir / "z.png").touch()
            (covers_dir / "A.png").touch()
            with unittest.mock.patch.object(make_wallpaper, "COVERS_DIR", covers_dir):
                self.assertEqual([path.name for path in make_wallpaper.get_cover_files()], ["A.png", "z.png"])

    def test_calculate_intermediate_size_covers_rotated_output(self):
        previous_width = make_wallpaper.CONFIG["width"]
        previous_height = make_wallpaper.CONFIG["height"]
        previous_rotation = make_wallpaper.CONFIG["rotation_angle"]
        previous_margin = make_wallpaper.CONFIG["canvas_margin"]
        try:
            make_wallpaper.CONFIG.update(width=800, height=450, rotation_angle=30, canvas_margin=100)
            width, height = make_wallpaper.calculate_intermediate_size()
            self.assertGreaterEqual(width, 800)
            self.assertGreaterEqual(height, 450)
        finally:
            make_wallpaper.CONFIG.update(
                width=previous_width,
                height=previous_height,
                rotation_angle=previous_rotation,
                canvas_margin=previous_margin,
            )

    def test_crop_to_output_returns_requested_size(self):
        previous_width = make_wallpaper.CONFIG["width"]
        previous_height = make_wallpaper.CONFIG["height"]
        try:
            make_wallpaper.CONFIG.update(width=20, height=10)
            result = make_wallpaper.crop_to_output(Image.new("RGB", (40, 30)))
            self.assertEqual(result.size, (20, 10))
        finally:
            make_wallpaper.CONFIG.update(width=previous_width, height=previous_height)

    def test_cli_creates_image_at_requested_path(self):
        project_dir = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            covers_dir = root / "covers"
            covers_dir.mkdir()
            Image.new("RGB", (30, 45), "blue").save(covers_dir / "cover.png")
            output = root / "nested" / "wallpaper.png"

            subprocess.run(
                [
                    sys.executable,
                    str(project_dir / "make_wallpaper.py"),
                    "--covers", str(covers_dir),
                    "--output", str(output),
                    "--width", "64",
                    "--height", "36",
                    "--rotation", "0",
                    "--cover-height", "12",
                    "--seed", "1",
                ],
                check=True,
                capture_output=True,
                text=True,
            )

            with Image.open(output) as result:
                self.assertEqual(result.size, (64, 36))

    def test_generate_wallpaper_accepts_paths_and_options(self):
        previous_config = make_wallpaper.CONFIG.copy()
        previous_covers_dir = make_wallpaper.COVERS_DIR
        previous_output_path = make_wallpaper.OUTPUT_PATH
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            covers_dir = root / "covers"
            covers_dir.mkdir()
            Image.new("RGB", (30, 45), "green").save(covers_dir / "cover.png")
            output = root / "wallpaper.png"
            messages = []
            try:
                result = make_wallpaper.generate_wallpaper(
                    covers_dir,
                    output,
                    {"width": 64, "height": 36, "rotation_angle": 0, "cover_height": 12},
                    messages.append,
                )
            finally:
                make_wallpaper.CONFIG.clear()
                make_wallpaper.CONFIG.update(previous_config)
                make_wallpaper.COVERS_DIR = previous_covers_dir
                make_wallpaper.OUTPUT_PATH = previous_output_path

            self.assertEqual(result, output.resolve())
            self.assertIn("Saved wallpaper", messages[-1])
            with Image.open(result) as image:
                self.assertEqual(image.size, (64, 36))


if __name__ == "__main__":
    unittest.main()
