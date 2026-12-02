"""Desktop interface for downloading covers and generating wallpaper collages."""

from __future__ import annotations

import json
import os
import queue
import sys
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from PIL import Image, ImageTk

import download_covers
import make_wallpaper


THEME_PALETTES = {
    "light": {
        "background": "#DFDAC8",
        "text": "#010B13",
        "muted": "#555555",
        "entry": "#FEFEFA",
        "button": "#FFEFD5",
        "selection": "#F0FFF0",
        "surface": "#EDEAE0",
        "border": "#BEBFC5",
        "button_text": "#000000",
        "accent": "#4A5D23",
        "accent_text": "#EDEAE0",
        "focus": "#4A5D23",
        "menu_hover": "#E3DAC9",
        "menu_hover_text": "#010B13",
        "disabled": "#98817B",
        "window_radius": "16px",
        "panel_radius": "12px",
        "control_radius": "8px",
        "menu_radius": "8px",
        "spacing": "6px",
        "menu_shadow": "strong",
    },
    "dark": {
        "background": "#1B1B1B",
        "text": "#d7d7d7",
        "muted": "#9FA6AA",
        "entry": "#1B1B1B",
        "button": "#26619C",
        "selection": "#4D5D53",
        "surface": "#010B13",
        "border": "#555555",
        "button_text": "#E3DAC9",
        "accent": "#C46210",
        "accent_text": "#000000",
        "focus": "#C46210",
        "menu_hover": "#A2A29F",
        "menu_hover_text": "#000000",
        "disabled": "#9fa6aa",
        "window_radius": "16px",
        "panel_radius": "12px",
        "control_radius": "8px",
        "menu_radius": "8px",
        "spacing": "6px",
        "menu_shadow": "strong",
    },
}


SETTING_KEYS = (
    "width",
    "height",
    "layout_direction",
    "rotation_angle",
    "cover_height",
    "gap",
    "cover_mode",
    "cover_darkening",
    "cover_darkening_strength",
    "final_darkening",
    "final_darkening_strength",
    "corner_radius",
    "random_seed",
    "repeat_covers",
)

UI_TEXTS = {
    "en": {
        "app_title": "Cover Collage Generator",
        "language": "Language",
        "theme": "Theme",
        "light": "Light",
        "dark": "Dark",
        "game_titles": "Game titles",
        "download_covers": "Download covers from Steam",
        "cover_folder": "Cover folder",
        "browse": "Browse",
        "wallpaper_settings": "Wallpaper settings",
        "size": "Size (width × height)",
        "layout": "Layout",
        "rotation": "Rotation angle",
        "cover_height_gap": "Cover height and gap",
        "cover_mode": "Cover size mode",
        "cover_darkening": "Cover darkening",
        "cover_strength": "Cover darkening strength",
        "final_darkening": "Final darkening",
        "final_strength_radius": "Final strength and corner radius",
        "random_seed": "Random seed",
        "repeat": "Repeat covers to fill the canvas",
        "save_image": "Save image",
        "generate": "Generate wallpaper",
        "preview": "Your wallpaper preview will appear here",
        "ready": "Ready",
        "no_titles_title": "No game titles",
        "no_titles_message": "Enter at least one game title first.",
        "invalid_settings_title": "Check wallpaper settings",
        "validation_error": "Enter valid numbers and choose values from the available lists.",
        "task_failed_title": "Task failed",
        "task_failed_status": "The task failed",
        "busy_title": "Task in progress",
        "busy_message": "Wait for the current task to finish before closing the app.",
        "save_failed_title": "Could not save settings",
        "downloading": "Downloading covers",
        "generating": "Generating wallpaper",
        "created": "Wallpaper created",
        "search_finished": "Cover search finished. Downloaded {count} image(s).",
        "task_progress": "{label}",
        "horizontal": "Horizontal",
        "vertical": "Vertical",
        "normal": "Normal",
        "large": "Large",
        "mixed": "Mixed",
        "none": "None",
        "uniform": "Uniform",
        "edge": "Edges",
        "corners": "Corners",
    },
    "uk": {
        "app_title": "Cover Collage Generator",
        "language": "Мова",
        "theme": "Тема",
        "light": "Світла",
        "dark": "Темна",
        "game_titles": "Назви ігор",
        "download_covers": "Завантажити обкладинки зі Steam",
        "cover_folder": "Папка з обкладинками",
        "browse": "Огляд",
        "wallpaper_settings": "Налаштування шпалер",
        "size": "Розмір (ширина × висота)",
        "layout": "Розкладка",
        "rotation": "Кут повороту",
        "cover_height_gap": "Висота обкладинки та відступ",
        "cover_mode": "Розмір обкладинок",
        "cover_darkening": "Затемнення обкладинок",
        "cover_strength": "Сила затемнення обкладинок",
        "final_darkening": "Затемнення результату",
        "final_strength_radius": "Сила та радіус затемнення кутів",
        "random_seed": "Seed випадковості",
        "repeat": "Повторювати обкладинки для заповнення полотна",
        "save_image": "Зберегти зображення",
        "generate": "Створити шпалеру",
        "preview": "Тут з'явиться попередній перегляд шпалер",
        "ready": "Готово",
        "no_titles_title": "Немає назв ігор",
        "no_titles_message": "Спочатку введіть хоча б одну назву гри.",
        "invalid_settings_title": "Перевірте налаштування шпалер",
        "validation_error": "Введіть коректні числа та виберіть значення зі списків.",
        "task_failed_title": "Помилка завдання",
        "task_failed_status": "Не вдалося виконати завдання",
        "busy_title": "Завдання виконується",
        "busy_message": "Дочекайтеся завершення поточного завдання перед закриттям програми.",
        "save_failed_title": "Не вдалося зберегти налаштування",
        "downloading": "Завантаження обкладинок",
        "generating": "Створення шпалер",
        "created": "Шпалеру створено",
        "search_finished": "Пошук завершено. Завантажено зображень: {count}.",
        "task_progress": "{label}",
        "horizontal": "Горизонтальна",
        "vertical": "Вертикальна",
        "normal": "Звичайний",
        "large": "Великий",
        "mixed": "Змішаний",
        "none": "Без затемнення",
        "uniform": "Рівномірне",
        "edge": "По краях",
        "corners": "У кутах",
    },
}


def user_data_dir() -> Path:
    """Return the standard per-user data folder for this application."""
    if sys.platform == "win32":
        base_dir = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
    elif sys.platform == "darwin":
        base_dir = Path.home() / "Library" / "Application Support"
    else:
        base_dir = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share"))
    return base_dir / "cover-collage"


def migrate_legacy_user_data(data_dir: Path) -> None:
    """Move saved files from the previous application folder when needed."""
    legacy_dir = data_dir.parent / "Game Cover Wallpaper"
    if not data_dir.exists() and legacy_dir.is_dir():
        legacy_dir.rename(data_dir)


def parse_game_list(value: str) -> list[str]:
    """Return unique non-empty game titles from the editor contents."""
    games = []
    seen = set()
    for line in value.splitlines():
        title = line.strip()
        if not title or title.startswith("#"):
            continue
        key = title.casefold()
        if key not in seen:
            seen.add(key)
            games.append(title)
    return games


def settings_from_values(values: dict[str, str | bool]) -> dict:
    """Convert editor values into validated wallpaper generator settings."""
    options = {
        "width": int(values["width"]),
        "height": int(values["height"]),
        "layout_direction": values["layout_direction"],
        "rotation_angle": float(values["rotation_angle"]),
        "cover_height": int(values["cover_height"]),
        "gap": int(values["gap"]),
        "cover_mode": values["cover_mode"],
        "cover_darkening": values["cover_darkening"],
        "cover_darkening_strength": float(values["cover_darkening_strength"]),
        "final_darkening": values["final_darkening"],
        "final_darkening_strength": float(values["final_darkening_strength"]),
        "corner_radius": float(values["corner_radius"]),
        "random_seed": int(values["random_seed"]),
        "repeat_covers": bool(values["repeat_covers"]),
    }
    if options["width"] < 1 or options["height"] < 1 or options["cover_height"] < 1:
        raise ValueError("Width, height, and cover height must be positive numbers.")
    if options["gap"] < 0:
        raise ValueError("Gap cannot be negative.")
    for key in ("cover_darkening_strength", "final_darkening_strength"):
        if not 0 <= options[key] <= 1:
            raise ValueError("Darkening strength must be between 0 and 1.")
    if options["corner_radius"] <= 0:
        raise ValueError("Corner radius must be greater than zero.")
    return options


class WallpaperApp:
    """Manage the window, local project files, and background tasks."""

    def __init__(self, root: tk.Tk):
        self.root = root
        self.data_dir = user_data_dir()
        migrate_legacy_user_data(self.data_dir)
        self.covers_dir = self.data_dir / "covers"
        self.games_file = self.data_dir / "games.txt"
        self.settings_file = self.data_dir / "settings.json"
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.covers_dir.mkdir(parents=True, exist_ok=True)
        self.messages = queue.Queue()
        self.photo = None
        self.buttons = []
        self.localized_widgets = []
        self.choice_displays = {}
        self.choice_controls = {}
        self.choice_options = {}
        self.busy = False

        self.root.title("Cover Collage Generator")
        self.root.geometry("1080x780")
        self.root.minsize(920, 680)
        self.root.protocol("WM_DELETE_WINDOW", self.close)

        self._create_variables()
        self._build_window()
        self._refresh_language()
        self._apply_theme()
        self.language_display.trace_add("write", self._select_language)
        self.theme_display.trace_add("write", self._select_theme)
        self._load_local_files()
        self.root.after(100, self._process_messages)

    def _create_variables(self):
        defaults = make_wallpaper.CONFIG
        saved = {}
        if self.settings_file.exists():
            try:
                saved = json.loads(self.settings_file.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                saved = {}
        if not isinstance(saved, dict):
            saved = {}
        self.language = saved.get("language", "en")
        if self.language not in UI_TEXTS:
            self.language = "en"
        self.theme = saved.get("theme", "light")
        if self.theme not in ("light", "dark"):
            self.theme = "light"

        self.values = {}
        for key in SETTING_KEYS:
            value = saved.get(key, defaults[key])
            self.values[key] = tk.BooleanVar(value=value) if isinstance(value, bool) else tk.StringVar(value=str(value))

        self.covers_var = tk.StringVar(value=str(self.covers_dir))
        self.output_var = tk.StringVar(value=str(Path.home() / "Pictures" / "cover-collage.png"))
        self.status_var = tk.StringVar(value="Ready")
        self.language_display = tk.StringVar(value="English" if self.language == "en" else "Українська")
        self.theme_display = tk.StringVar(value="Light" if self.theme == "light" else "Dark")

    def _build_window(self):
        spacing = int(THEME_PALETTES[self.theme]["spacing"].removesuffix("px"))
        body = ttk.Frame(self.root, padding=spacing)
        body.pack(fill="both", expand=True)
        body.columnconfigure(0, weight=1, minsize=370)
        body.columnconfigure(1, weight=2)
        body.rowconfigure(0, weight=1)

        controls = ttk.Frame(body)
        controls.grid(row=0, column=0, sticky="nsew", padx=(0, spacing))
        preview = ttk.Frame(body)
        preview.grid(row=0, column=1, sticky="nsew")
        preview.columnconfigure(0, weight=1)
        preview.rowconfigure(0, weight=1)

        preferences = ttk.Frame(controls)
        preferences.pack(fill="x", pady=(0, spacing))
        self._label(preferences, "language").pack(side="left")
        self.language_combo = ttk.Combobox(
            preferences,
            textvariable=self.language_display,
            values=("English", "Українська"),
            state="readonly",
            width=12,
        )
        self.language_combo.pack(side="left", padx=(4, 12))
        self._label(preferences, "theme").pack(side="left")
        self.theme_combo = ttk.Combobox(
            preferences,
            textvariable=self.theme_display,
            values=("Light", "Dark"),
            state="readonly",
            width=9,
        )
        self.theme_combo.pack(side="left", padx=(4, 0))

        games_frame = self._labelframe(controls, "game_titles")
        games_frame.pack(fill="x", pady=(0, spacing))
        self.games_text = tk.Text(games_frame, height=7, wrap="word", undo=True)
        self.games_text.pack(fill="x")
        self._add_button(
            games_frame,
            "download_covers",
            self.download_covers,
        ).pack(fill="x", pady=(spacing, 0))

        sources = self._labelframe(controls, "cover_folder")
        sources.pack(fill="x", pady=(0, spacing))
        self._path_row(sources, self.covers_var, self.choose_covers_folder)

        settings = self._labelframe(controls, "wallpaper_settings")
        settings.pack(fill="x", pady=(0, spacing))
        self._setting_row(settings, "size", ("width", "height"))
        self._setting_row(settings, "layout", ("layout_direction",), choices=("horizontal", "vertical"))
        self._setting_row(settings, "rotation", ("rotation_angle",))
        self._setting_row(settings, "cover_height_gap", ("cover_height", "gap"))
        self._setting_row(settings, "cover_mode", ("cover_mode",), choices=("normal", "large", "mixed"))
        self._setting_row(settings, "cover_darkening", ("cover_darkening",), choices=("none", "uniform", "edge", "corners"))
        self._setting_row(settings, "cover_strength", ("cover_darkening_strength",))
        self._setting_row(settings, "final_darkening", ("final_darkening",), choices=("none", "uniform", "edge", "corners"))
        self._setting_row(settings, "final_strength_radius", ("final_darkening_strength", "corner_radius"))
        self._setting_row(settings, "random_seed", ("random_seed",))
        repeat = ttk.Checkbutton(settings, variable=self.values["repeat_covers"], style="Panel.TCheckbutton")
        self._register(repeat, "repeat")
        repeat.pack(anchor="w", pady=(spacing // 2, 0))

        footer = ttk.Frame(body)
        footer.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(spacing, 0))
        output = self._labelframe(footer, "save_image")
        output.pack(side="left", fill="x", expand=True, padx=(0, spacing))
        self._path_row(output, self.output_var, self.choose_output_file)
        self._add_button(footer, "generate", self.generate).pack(side="left", fill="y")

        self.preview_label = self._label(preview, "preview", anchor="center")
        self.preview_label.grid(row=0, column=0, sticky="nsew")
        ttk.Label(preview, textvariable=self.status_var, style="Muted.TLabel").grid(
            row=1, column=0, sticky="w", pady=(8, 2)
        )
        self.progress = ttk.Progressbar(preview, mode="indeterminate")
        self.progress.grid(row=2, column=0, sticky="ew", pady=(0, 8))
        self.log = tk.Text(preview, height=8, state="disabled", wrap="word")
        self.log.grid(row=3, column=0, sticky="ew")

    def _path_row(self, parent, variable, command):
        row = ttk.Frame(parent, style="Panel.TFrame")
        row.pack(fill="x")
        ttk.Entry(row, textvariable=variable).pack(side="left", fill="x", expand=True)
        self._button(row, "browse", command).pack(side="left", padx=(6, 0))

    def _setting_row(self, parent, label, keys, choices=None):
        row = ttk.Frame(parent, style="Panel.TFrame")
        row.pack(fill="x", pady=2)
        self._label(row, label, style="Panel.TLabel").pack(side="left", fill="x", expand=True)
        for key in keys:
            if choices:
                display = tk.StringVar(value=self._text(self.values[key].get()))
                control = ttk.Combobox(
                    row,
                    textvariable=display,
                    values=tuple(self._text(choice) for choice in choices),
                    state="readonly",
                    width=11,
                )
                self.choice_displays[key] = display
                self.choice_controls[key] = control
                self.choice_options[key] = choices
                control.bind("<<ComboboxSelected>>", lambda _event, setting=key: self._set_choice(setting))
            else:
                control = ttk.Entry(row, textvariable=self.values[key], width=11)
            control.pack(side="left", padx=(4, 0))

    def _text(self, key):
        return UI_TEXTS[self.language][key]

    def _register(self, widget, key):
        self.localized_widgets.append((widget, key))
        return widget

    def _label(self, parent, key, **kwargs):
        return self._register(ttk.Label(parent, text=self._text(key), **kwargs), key)

    def _labelframe(self, parent, key):
        padding = int(THEME_PALETTES[self.theme]["spacing"].removesuffix("px"))
        return self._register(ttk.LabelFrame(parent, text=self._text(key), padding=padding), key)

    def _button(self, parent, key, command):
        return self._register(ttk.Button(parent, text=self._text(key), command=command), key)

    def _add_button(self, parent, key, command):
        button = self._button(parent, key, command)
        self.buttons.append(button)
        return button

    def _refresh_language(self, *_):
        self.root.title(self._text("app_title"))
        for widget, key in self.localized_widgets:
            widget.configure(text=self._text(key))
        self.theme_combo.configure(values=(self._text("light"), self._text("dark")))
        self.theme_display.set(self._text(self.theme))
        for key, control in self.choice_controls.items():
            control.configure(values=tuple(self._text(choice) for choice in self.choice_options[key]))
            self.choice_displays[key].set(self._text(self.values[key].get()))
        if not self.busy:
            self.status_var.set(self._text("ready"))

    def _select_language(self, *_):
        self.language = "uk" if self.language_display.get() == "Українська" else "en"
        self._refresh_language()

    def _select_theme(self, *_):
        self.theme = "dark" if self.theme_display.get() in ("Dark", "Темна") else "light"
        self._apply_theme()

    def _set_choice(self, key):
        display = self.choice_displays[key].get()
        for option in self.choice_options[key]:
            if self._text(option) == display:
                self.values[key].set(option)
                break

    def _apply_theme(self):
        colors = THEME_PALETTES[self.theme]
        spacing = int(colors["spacing"].removesuffix("px"))
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure("TFrame", background=colors["background"])
        style.configure("Panel.TFrame", background=colors["surface"])
        style.configure("TLabel", background=colors["background"], foreground=colors["text"])
        style.configure("Panel.TLabel", background=colors["surface"], foreground=colors["muted"])
        style.configure("Muted.TLabel", background=colors["background"], foreground=colors["muted"])
        style.configure(
            "TLabelframe",
            background=colors["surface"],
            foreground=colors["text"],
            bordercolor=colors["border"],
            borderwidth=1,
            relief="solid",
        )
        style.configure("TLabelframe.Label", background=colors["surface"], foreground=colors["text"])
        style.configure(
            "TButton",
            background=colors["button"],
            foreground=colors["button_text"],
            bordercolor=colors["border"],
            focuscolor=colors["focus"],
            padding=(spacing, max(4, spacing // 2)),
        )
        style.map(
            "TButton",
            background=[("disabled", colors["surface"]), ("active", colors["accent"])],
            foreground=[("disabled", colors["disabled"]), ("active", colors["accent_text"])],
        )
        style.configure(
            "TCheckbutton",
            background=colors["background"],
            foreground=colors["text"],
            indicatorcolor=colors["accent"],
        )
        style.configure(
            "Panel.TCheckbutton",
            background=colors["surface"],
            foreground=colors["text"],
            indicatorcolor=colors["accent"],
        )
        style.map(
            "TCheckbutton",
            foreground=[("disabled", colors["disabled"])],
        )
        style.map(
            "Panel.TCheckbutton",
            foreground=[("disabled", colors["disabled"])],
        )
        style.configure(
            "TEntry",
            fieldbackground=colors["entry"],
            foreground=colors["text"],
            bordercolor=colors["border"],
            focuscolor=colors["focus"],
            insertcolor=colors["text"],
            padding=(spacing, max(3, spacing // 2)),
        )
        style.configure(
            "TCombobox",
            fieldbackground=colors["entry"],
            foreground=colors["text"],
            arrowcolor=colors["text"],
            bordercolor=colors["border"],
            focuscolor=colors["focus"],
            padding=(spacing // 2, max(3, spacing // 3)),
        )
        style.map(
            "TCombobox",
            fieldbackground=[("readonly", colors["entry"])],
            foreground=[("readonly", colors["text"])],
            selectbackground=[("readonly", colors["menu_hover"])],
            selectforeground=[("readonly", colors["menu_hover_text"])],
        )
        style.configure(
            "Horizontal.TProgressbar",
            background=colors["accent"],
            bordercolor=colors["border"],
            troughcolor=colors["entry"],
        )
        self.root.configure(background=colors["background"])
        options = (
            ("*Menu.background", colors["surface"]),
            ("*Menu.foreground", colors["text"]),
            ("*Menu.activeBackground", colors["menu_hover"]),
            ("*Menu.activeForeground", colors["menu_hover_text"]),
            ("*TCombobox*Listbox.background", colors["surface"]),
            ("*TCombobox*Listbox.foreground", colors["text"]),
            ("*TCombobox*Listbox.selectBackground", colors["menu_hover"]),
            ("*TCombobox*Listbox.selectForeground", colors["menu_hover_text"]),
        )
        for option, color in options:
            self.root.option_add(option, color)
        comboboxes = (self.language_combo, self.theme_combo, *self.choice_controls.values())
        for combobox in comboboxes:
            try:
                popup = combobox.tk.call("ttk::combobox::PopdownWindow", str(combobox))
                combobox.tk.call(
                    f"{popup}.f.l",
                    "configure",
                    "-background",
                    colors["surface"],
                    "-foreground",
                    colors["text"],
                    "-selectbackground",
                    colors["menu_hover"],
                    "-selectforeground",
                    colors["menu_hover_text"],
                )
            except tk.TclError:
                continue
        for widget in (self.games_text, self.log):
            widget.configure(
                background=colors["entry"],
                foreground=colors["text"],
                insertbackground=colors["text"],
                selectbackground=colors["selection"],
                selectforeground=colors["text"],
            )

    def _load_local_files(self):
        if self.games_file.exists():
            text = self.games_file.read_text(encoding="utf-8")
        else:
            text = "Doom\nHalf-Life\nPortal 2\n"
        self.games_text.insert("1.0", text)

    def _save_local_files(self):
        self.data_dir.mkdir(parents=True, exist_ok=True)
        games = self.games_text.get("1.0", "end-1c")
        self.games_file.write_text(games.rstrip() + "\n", encoding="utf-8")
        settings = {key: variable.get() for key, variable in self.values.items()}
        settings["language"] = self.language
        settings["theme"] = self.theme
        self.settings_file.write_text(json.dumps(settings, indent=2), encoding="utf-8")

    def choose_covers_folder(self):
        selected = filedialog.askdirectory(initialdir=self.covers_var.get())
        if selected:
            self.covers_var.set(selected)

    def choose_output_file(self):
        initial_dir = Path(self.output_var.get()).expanduser().parent
        if not initial_dir.exists():
            initial_dir = Path.home()
        selected = filedialog.asksaveasfilename(
            initialdir=initial_dir,
            initialfile=Path(self.output_var.get()).name,
            defaultextension=".png",
            filetypes=(("PNG image", "*.png"), ("JPEG image", "*.jpg *.jpeg")),
        )
        if selected:
            self.output_var.set(selected)

    def download_covers(self):
        games = parse_game_list(self.games_text.get("1.0", "end-1c"))
        if not games:
            messagebox.showinfo(self._text("no_titles_title"), self._text("no_titles_message"))
            return
        try:
            self._save_local_files()
        except OSError as error:
            messagebox.showerror(self._text("save_failed_title"), str(error))
            return
        self.covers_dir = Path(self.covers_var.get()).expanduser()
        self._start_task(self._text("downloading"), self._download_worker, games)

    def generate(self):
        try:
            options = settings_from_values({key: value.get() for key, value in self.values.items()})
        except (TypeError, ValueError) as error:
            message = str(error) if self.language == "en" else self._text("validation_error")
            messagebox.showerror(self._text("invalid_settings_title"), message)
            return
        output_value = self.output_var.get().strip()
        output = Path(output_value).expanduser() if output_value else Path.home() / "Pictures" / "cover-collage.png"
        if not output.suffix:
            output = output.with_suffix(".png")
            self.output_var.set(str(output))
        try:
            self._save_local_files()
        except OSError as error:
            messagebox.showerror(self._text("save_failed_title"), str(error))
            return
        self._start_task(self._text("generating"), self._generate_worker, options, output)

    def _start_task(self, label, worker, *args):
        self._set_busy(True)
        self.status_var.set(label)
        self._append_log(self._text("task_progress").format(label=label))
        threading.Thread(target=self._run_worker, args=(worker, args), daemon=True).start()

    def _run_worker(self, worker, args):
        try:
            result = worker(*args)
            self.messages.put(("done", result))
        except Exception as error:
            self.messages.put(("error", error))

    def _download_worker(self, games):
        report = self.data_dir / "download_report.csv"
        rows = download_covers.download_games(
            games,
            self.covers_dir,
            report,
            lambda index, total, name, status: self.messages.put(
                ("progress", f"[{index}/{total}] {name}: {status}")
            ),
        )
        self.messages.put(("log", f"Report saved to {report}"))
        return {"kind": "download", "rows": rows}

    def _generate_worker(self, options, output):
        return {
            "kind": "image",
            "path": make_wallpaper.generate_wallpaper(
                Path(self.covers_var.get()).expanduser(),
                output,
                options,
                lambda message: self.messages.put(("log", message)),
            ),
        }

    def _process_messages(self):
        try:
            while True:
                kind, value = self.messages.get_nowait()
                if kind == "progress":
                    self.status_var.set(value)
                    self._append_log(value)
                elif kind == "log":
                    self._append_log(value)
                elif kind == "error":
                    self._set_busy(False)
                    self.status_var.set(self._text("task_failed_status"))
                    messagebox.showerror(self._text("task_failed_title"), str(value))
                    self._append_log(str(value))
                elif kind == "done":
                    self._set_busy(False)
                    result = value
                    if result["kind"] == "image":
                        self.output_var.set(str(result["path"]))
                        self._show_preview(Path(result["path"]))
                        self.status_var.set(self._text("created"))
                    else:
                        downloaded = sum(status.startswith("downloaded:") for _, status, _ in result["rows"])
                        self.status_var.set(self._text("search_finished").format(count=downloaded))
        except queue.Empty:
            pass
        self.root.after(100, self._process_messages)

    def _show_preview(self, path: Path):
        with Image.open(path) as image:
            preview = image.copy()
        preview.thumbnail((650, 520), Image.Resampling.LANCZOS)
        self.photo = ImageTk.PhotoImage(preview)
        self.preview_label.configure(image=self.photo, text="")

    def _append_log(self, message):
        self.log.configure(state="normal")
        self.log.insert("end", f"{message}\n")
        self.log.see("end")
        self.log.configure(state="disabled")

    def _set_busy(self, busy):
        self.busy = busy
        for button in self.buttons:
            button.configure(state="disabled" if busy else "normal")
        if busy:
            self.progress.start(12)
        else:
            self.progress.stop()

    def close(self):
        if self.busy:
            messagebox.showinfo(self._text("busy_title"), self._text("busy_message"))
            return
        try:
            self._save_local_files()
        except OSError as error:
            messagebox.showerror(self._text("save_failed_title"), str(error))
            return
        self.root.destroy()


def main():
    """Start the desktop application."""
    root = tk.Tk()
    WallpaperApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
