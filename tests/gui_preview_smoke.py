"""Check that the desktop preview widget accepts and retains a generated image."""

from __future__ import annotations

import tempfile
import sys
from pathlib import Path

import customtkinter as ctk
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import app


def main():
    """Create a temporary image and display it in the desktop preview."""
    with tempfile.TemporaryDirectory() as directory:
        data_dir = Path(directory) / "data"
        image_path = Path(directory) / "preview.png"
        Image.new("RGB", (320, 180), "#4A5D23").save(image_path)
        app.user_data_dir = lambda: data_dir

        root = ctk.CTk()
        interface = app.WallpaperApp(root)
        root.update()
        interface._show_preview(image_path)
        root.update()

        if not interface.preview_label.winfo_ismapped():
            raise RuntimeError("The preview label is not visible.")
        if interface.preview_label._image is not interface.photo:
            raise RuntimeError("The generated preview image was not attached to its label.")

        root.destroy()
        print("Desktop preview smoke test passed.")


if __name__ == "__main__":
    main()
