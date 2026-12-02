# Game Cover Wallpaper

**Create a wallpaper collage from game cover images you already have.** This small Python project can also search Steam for matching cover images. Downloaded artwork and generated wallpapers stay on your computer and are not included in this repository.

[Українська версія README](README.uk.md)

## What it does today

- `download_covers.py` searches Steam's public store search for each game title, downloads an available vertical cover image, and writes a CSV report. It requires an internet connection. No API key is needed.
- `make_wallpaper.py` reads local JPG, PNG, or WebP images, arranges them into rows or columns, rotates and crops the collage, and saves the result as an image.
- `app.py` provides a desktop interface for entering titles, downloading covers, setting up a collage, previewing the generated image, and choosing where to save it.

The desktop interface supports English and Ukrainian, plus light and dark themes. It remembers the selected language, theme, game list, and wallpaper settings.

The app keeps its local data in `%LOCALAPPDATA%\Game Cover Wallpaper` on Windows, `~/Library/Application Support/Game Cover Wallpaper` on macOS, and `${XDG_DATA_HOME:-~/.local/share}/Game Cover Wallpaper` on Linux.

The scripts run separately. The downloader does not guarantee a result for every title. It only accepts a normalized exact title match to avoid silently downloading the wrong game's cover.

## Quick start on Windows

### 1. Download the project

On the GitHub repository page, choose **Code**, then **Download ZIP**. Extract the ZIP into a folder. If you already use Git, open PowerShell where you want the project and run:

```powershell
git clone https://github.com/USERNAME/REPOSITORY.git
cd REPOSITORY
```

Replace the example URL and folder name with the values shown on the repository's GitHub page.

### 2. Install Python dependencies

Install Python 3.10 or newer from [python.org](https://www.python.org/downloads/). During setup, enable **Add Python to PATH**. Then open PowerShell in the project folder. In File Explorer, you can open the folder, select its address bar, type `powershell`, and press Enter.

Create a private Python environment for this project and install its dependencies:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

If PowerShell blocks environment activation, run the environment's Python directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Use that same executable in place of `python` in the commands below.

### 3. Open the desktop app

```powershell
python app.py
```

The app starts with a short sample list you can edit. It saves your game list and wallpaper settings in your user data folder, outside the project. Covers downloaded by the app are saved in a `covers` subfolder there.

If you prefer the command-line tools, copy the example list to a local file:

Copy the example list to a local file:

```powershell
Copy-Item games.example.txt games.txt
```

Open `games.txt` in Notepad. Put one game title on each line, then save the file. The personal list is ignored by Git and will remain local.

### 4. Download covers (optional)

In the app, select **Download covers from Steam**. This needs an internet connection. You can also run the downloader in PowerShell:

```powershell
python download_covers.py
```

Downloaded images go into `covers/`. The search report is written to `download_report.csv`. Steam may not have an exact match or a suitable cover for every title.

You can skip this step and put your own JPG, PNG, or WebP images into `covers/` instead.

### 5. Create the wallpaper

In the app, choose the cover folder, adjust the settings, set a destination, and select **Generate wallpaper**. A preview appears when generation is complete.

To create a wallpaper from PowerShell instead, run:

```powershell
python make_wallpaper.py
```

The generated image is saved as `wallpaper.png` in the project folder. The script uses the settings near the top of `make_wallpaper.py` unless you override its command-line options.

## Linux and macOS

The scripts and desktop app can also run on Linux and macOS. Install Python 3.10 or newer, then open a terminal in the project folder and run:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp games.example.txt games.txt
python app.py
python download_covers.py
python make_wallpaper.py
```

On Linux, you may need to install your distribution's Tk package for the desktop window to open. For Debian or Ubuntu, this package is named `python3-tk`. The download step is optional if you already have images in `covers/`.

The app keeps its list, settings, report, and downloaded covers in the operating system's user data folder. It does not modify the repository's example list.

## Command-line options

Set custom paths for the downloader:

```sh
python download_covers.py --games games.txt --covers covers --report download_report.csv
```

Set the input folder, output path, dimensions, layout, rotation, cover height, gap, and random seed for the generator:

```sh
python make_wallpaper.py --covers covers --output output/my-wallpaper.png --width 2560 --height 1440 --layout vertical --rotation 0 --cover-height 240 --gap 8 --seed 7
```

Run either command with `--help` to see its available options. The same input files and seed produce the same cover order.

## Tests

The tests do not contact Steam. They use mocked search responses and temporary images:

```sh
python -m unittest discover -s tests -v
```

GitHub Actions runs this test suite on pushes and pull requests.

## Project direction

Running the source version requires Python and the listed dependencies to be installed manually. The downloadable desktop builds include the Python runtime and project dependencies.

The **Build desktop app** workflow can create downloadable packages for Windows x64, Linux x64, Intel Macs, and Apple Silicon Macs. Run it from the **Actions** tab or push a version tag such as `v0.1.0`. When the workflow finishes, download the package from that run's **Artifacts** section. These are unsigned developer builds, not published release installers. Windows or macOS may show a warning for an unsigned download. Linux builds require a compatible system `glibc` version and may need system libraries that are not bundled.

The build workflow does not sign or notarize its packages and does not create a setup wizard. Future work should make signed releases easier to install and explain platform security prompts, file storage, and the optional Steam download step.

Movie artwork could be considered later as another type of input. The current downloader and example list are for games only.

## Artwork and trademarks

This repository contains project code and a short example list of game titles. Cover art, other game imagery, titles, logos, and trademarks belong to their respective rights holders. This project's license does not grant rights to those materials. Check the applicable rights and source terms before downloading, using, or sharing artwork. Users are responsible for the material they choose to use.

## Code license

The code is covered by the custom non-commercial attribution license in [LICENSE](LICENSE). It requires crediting the author, linking to the project, and keeping the same terms when redistributing derivatives. This is a source-available license, not a standard open-source license.
