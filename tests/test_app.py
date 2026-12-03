import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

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
            self.assertEqual(app.user_data_dir(), Path("C:/Users/Test/Data/cover-collage"))

    def test_theme_palettes_have_the_same_color_roles(self):
        expected = {
            "background", "text", "muted", "entry", "button", "selection", "surface", "border",
            "button_text", "accent", "accent_text", "focus", "menu_hover", "menu_hover_text",
            "disabled", "window_radius", "panel_radius", "control_radius", "menu_radius", "spacing",
            "menu_shadow",
        }
        self.assertEqual(set(app.THEME_PALETTES["light"]), expected)
        self.assertEqual(set(app.THEME_PALETTES["dark"]), expected)
        self.assertEqual(app.THEME_PALETTES["dark"]["text"], "#d7d7d7")
        self.assertEqual(app.THEME_PALETTES["light"]["window_radius"], "16px")

    def test_theme_styles_use_accent_for_primary_button_and_fixed_radii(self):
        instance = app.WallpaperApp.__new__(app.WallpaperApp)
        for theme in ("light", "dark"):
            instance.theme = theme
            colors = app.THEME_PALETTES[theme]

            primary = instance._style_options("primary_button", colors)
            normal = instance._style_options("button", colors)
            combo = instance._style_options("combo", colors)

            self.assertEqual(primary["fg_color"], colors["accent"])
            self.assertEqual(primary["text_color"], colors["accent_text"])
            self.assertEqual(normal["fg_color"], colors["button"])
            self.assertEqual(combo["corner_radius"], 8)
            self.assertEqual(instance._style_options("text", colors)["border_width"], 1)

    def test_label_frame_returns_both_panel_and_content_container(self):
        instance = app.WallpaperApp.__new__(app.WallpaperApp)
        instance.theme = "light"
        instance.styled_widgets = []
        panel = Mock()
        content = Mock()

        with patch("app.ctk.CTkFrame", side_effect=(panel, content)), patch.object(
            instance, "_label"
        ) as label:
            actual_panel, actual_content = instance._labelframe(object(), "game_titles")

        self.assertIs(actual_panel, panel)
        self.assertIs(actual_content, content)
        label.assert_called_once()

    def test_set_busy_starts_customtkinter_progress_without_interval_argument(self):
        instance = app.WallpaperApp.__new__(app.WallpaperApp)
        instance.buttons = []
        instance.progress = Mock()

        instance._set_busy(True)

        self.assertTrue(instance.busy)
        instance.progress.start.assert_called_once_with()

        instance._set_busy(False)

        self.assertFalse(instance.busy)
        instance.progress.stop.assert_called_once_with()

    def test_save_local_files_recreates_missing_data_directory(self):
        class TextEditor:
            def get(self, *_args):
                return "Portal 2"

        class Value:
            def get(self):
                return "1920"

        with tempfile.TemporaryDirectory() as directory:
            data_dir = Path(directory) / "deleted" / "cover-collage"
            instance = app.WallpaperApp.__new__(app.WallpaperApp)
            instance.data_dir = data_dir
            instance.games_file = data_dir / "games.txt"
            instance.settings_file = data_dir / "settings.json"
            instance.games_text = TextEditor()
            instance.values = {"width": Value()}
            instance.language = "en"
            instance.theme = "light"

            instance._save_local_files()

            self.assertEqual(instance.games_file.read_text(encoding="utf-8"), "Portal 2\n")
            self.assertIn('"language": "en"', instance.settings_file.read_text(encoding="utf-8"))

    def test_migrate_legacy_user_data_when_new_directory_is_missing(self):
        with tempfile.TemporaryDirectory() as directory:
            base_dir = Path(directory)
            legacy_dir = base_dir / "Game Cover Wallpaper"
            legacy_dir.mkdir()
            (legacy_dir / "games.txt").write_text("Portal 2\n", encoding="utf-8")
            new_dir = base_dir / "cover-collage"

            app.migrate_legacy_user_data(new_dir)

            self.assertFalse(legacy_dir.exists())
            self.assertEqual((new_dir / "games.txt").read_text(encoding="utf-8"), "Portal 2\n")


if __name__ == "__main__":
    unittest.main()
