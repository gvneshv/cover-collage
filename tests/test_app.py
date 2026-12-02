import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import app


class DesktopAppHelpersTests(unittest.TestCase):
    def test_ui_languages_define_the_same_text_keys(self):
        self.assertEqual(set(app.UI_TEXTS["en"]), set(app.UI_TEXTS["uk"]))

    def test_parse_game_list_ignores_comments_and_duplicates(self):
        self.assertEqual(
            app.parse_game_list("Doom\n# Ignore me\ndoom\nPortal 2\n"),
            ["Doom", "Portal 2"],
        )

    def test_settings_from_values_converts_editor_values(self):
        options = app.settings_from_values(
            {
                "width": "1920",
                "height": "1080",
                "layout_direction": "vertical",
                "rotation_angle": "-20",
                "cover_height": "240",
                "gap": "8",
                "cover_mode": "mixed",
                "cover_darkening": "none",
                "cover_darkening_strength": "0.2",
                "final_darkening": "corners",
                "final_darkening_strength": "0.8",
                "corner_radius": "0.4",
                "random_seed": "7",
                "repeat_covers": True,
            }
        )
        self.assertEqual(options["width"], 1920)
        self.assertEqual(options["rotation_angle"], -20)
        self.assertTrue(options["repeat_covers"])

    def test_settings_reject_out_of_range_darkening(self):
        values = {
            "width": "1920",
            "height": "1080",
            "layout_direction": "horizontal",
            "rotation_angle": "0",
            "cover_height": "240",
            "gap": "0",
            "cover_mode": "normal",
            "cover_darkening": "none",
            "cover_darkening_strength": "1.2",
            "final_darkening": "none",
            "final_darkening_strength": "0",
            "corner_radius": "0.4",
            "random_seed": "42",
            "repeat_covers": False,
        }
        with self.assertRaisesRegex(ValueError, "Darkening strength"):
            app.settings_from_values(values)

    def test_user_data_dir_uses_local_app_data_on_windows(self):
        with patch.object(app.sys, "platform", "win32"), patch.dict(os.environ, {"LOCALAPPDATA": "C:/Users/Test/Data"}):
            self.assertEqual(app.user_data_dir(), Path("C:/Users/Test/Data/Game Cover Wallpaper"))


if __name__ == "__main__":
    unittest.main()
