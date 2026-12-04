# Cover Collage Generator

**Create a wallpaper collage from game cover images you already have.** This small Python project can also search Steam for matching cover images. Downloaded artwork and generated wallpapers stay on your computer and are not included in this repository.

[Українська версія README](README.uk.md)

Choose your system: [Windows](#windows) | [Linux](#linux) | [macOS source setup](#macos)

## What it does today

- `download_covers.py` searches Steam's public store search for each game title, downloads an available vertical cover image, and writes a CSV report. It requires an internet connection. No API key is needed.
- `make_wallpaper.py` reads local JPG, PNG, or WebP images, arranges them into rows or columns, rotates and crops the collage, and saves the result as an image.
- `app.py` provides a desktop interface for entering titles, downloading covers, setting up a collage, previewing the generated image, and choosing where to save it.

The desktop interface supports English and Ukrainian, plus light and dark themes. It remembers the selected language, theme, game list, and wallpaper settings.

Download the latest release builds: [Windows x64](https://github.com/gvneshv/cover-collage/releases/latest/download/CoverCollageGenerator-windows-x64.zip) | [Linux x64](https://github.com/gvneshv/cover-collage/releases/latest/download/CoverCollageGenerator-linux-x64.tar.gz). After a release is published, GitHub Actions builds these archives and attaches them to the release. The links may take a few minutes to become available while the build runs.

The app keeps its local data in `%LOCALAPPDATA%\cover-collage` on Windows, `~/Library/Application Support/cover-collage` on macOS, and `${XDG_DATA_HOME:-~/.local/share}/cover-collage` on Linux.

The downloader does not guarantee a result for every title. It only accepts a normalized exact title match to avoid silently downloading the wrong game's cover.

## Windows

### Download and run the prebuilt app

1. Download [CoverCollageGenerator-windows-x64.zip](https://github.com/gvneshv/cover-collage/releases/latest/download/CoverCollageGenerator-windows-x64.zip) from the latest release.
2. Extract the ZIP file.
3. Open `CoverCollageGenerator.exe`.

Windows may show a security warning because this build is not signed. The app does not install itself. It saves its settings and downloaded covers in your user data folder.

### Run from source

On the GitHub repository page, choose **Code**, then **Download ZIP**. Extract the ZIP into a folder. If you already use Git, open PowerShell where you want the project and run:

```powershell
git clone https://github.com/gvneshv/cover-collage.git
cd cover-collage
```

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

Open the desktop app:

```powershell
python app.py
```

The app opens with a short sample list. Edit it, optionally download covers, adjust the collage, choose where to save it, and select **Generate wallpaper**. Your game list and settings are stored outside the project folder.

## Linux

### Download and run the prebuilt app

1. Download [CoverCollageGenerator-linux-x64.tar.gz](https://github.com/gvneshv/cover-collage/releases/latest/download/CoverCollageGenerator-linux-x64.tar.gz) from the latest release.
2. Extract the archive.
3. Open the extracted folder and launch `CoverCollageGenerator`. If your file manager asks, confirm that the file can run as a program.

The Linux build targets Ubuntu 24.04. Other distributions need a compatible `glibc` version and may require system libraries that are not bundled. The app does not install itself and keeps its data in your user data folder.

### Run from source

Install Python 3.10 or newer. On Ubuntu or Debian, install Tk support with:

```sh
sudo apt-get install python3-tk
```

Download and extract the ZIP from [GitHub](https://github.com/gvneshv/cover-collage), or clone the project:

```sh
git clone https://github.com/gvneshv/cover-collage.git
cd cover-collage
```

In a terminal opened in the project folder, run:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

Other Linux distributions may provide Tk as a separate package. Install it with your package manager if the app reports that Tk is unavailable.

The app keeps its list, settings, and downloaded covers in the operating system's user data folder.

## macOS

Install Python 3.10 or newer from [python.org](https://www.python.org/downloads/). Download and extract the ZIP from [GitHub](https://github.com/gvneshv/cover-collage), or clone it in Terminal:

```sh
git clone https://github.com/gvneshv/cover-collage.git
cd cover-collage
```

Open Terminal in the project folder and run:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

## Optional command-line tools

The desktop app is the recommended way to download covers and generate a collage. The command-line tools are available for users who prefer a terminal.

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

To experiment with the desktop layout, colors, corner radii, spacing, and menu appearance, open [the theme playground](docs/desktop-theme-playground.html) in a web browser. It is a visual reference only and does not generate images.

The tests do not contact Steam. They use mocked search responses and temporary images:

```sh
python -m unittest discover -s tests -v
```

GitHub Actions runs this test suite on pushes and pull requests.

## Project direction

Running the source version requires Python and the listed dependencies to be installed manually. The downloadable desktop builds include the Python runtime and project dependencies.

The **Build Windows and Linux apps** workflow creates temporary test artifacts after pushes to `main`. When a GitHub Release is published, it builds the same Windows x64 and Linux x64 archives and attaches them to that release. Actions artifacts expire after 14 days. Release assets remain available until they are removed from the release. macOS source instructions remain available above, but packaged macOS builds are not provided yet.

GitHub's **Source code (zip)** and **Source code (tar.gz)** links contain the tagged source tree, not the built app. Use the platform links at the top of this README to download the packaged application.

The build workflow does not sign or notarize its packages and does not create a setup wizard. Future work should make signed releases easier to install and explain platform security prompts, file storage, and the optional Steam download step.

Movie artwork could be considered later as another type of input. The current downloader and example list are for games only.

## Artwork and trademarks

This repository contains project code and a short example list of game titles. Cover art, other game imagery, titles, logos, and trademarks belong to their respective rights holders. This project's license does not grant rights to those materials. Check the applicable rights and source terms before downloading, using, or sharing artwork. Users are responsible for the material they choose to use.

## Code license

The code is covered by the custom non-commercial attribution license in [LICENSE](LICENSE). It requires crediting the author, linking to the project, and keeping the same terms when redistributing derivatives. This is a source-available license, not a standard open-source license.
