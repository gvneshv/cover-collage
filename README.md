# Game Cover Wallpaper

**Create a wallpaper collage from game cover images you already have.** This small Python project can also search Steam for matching cover images. Downloaded artwork and generated wallpapers stay on your computer and are not included in this repository.

[Українська версія README](README.uk.md)

## What it does today

- `download_covers.py` searches Steam's public store search for each game title, downloads an available vertical cover image, and writes a CSV report. It requires an internet connection. No API key is needed.
- `make_wallpaper.py` reads local JPG, PNG, or WebP images, arranges them into rows or columns, rotates and crops the collage, and saves the result as an image.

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

### 3. Prepare your game list

Copy the example list to a local file:

```powershell
Copy-Item games.example.txt games.txt
```

Open `games.txt` in Notepad. Put one game title on each line, then save the file. The personal list is ignored by Git and will remain local.

### 4. Download covers (optional)

```powershell
python download_covers.py
```

Downloaded images go into `covers/`. The search report is written to `download_report.csv`. Steam may not have an exact match or a suitable cover for every title.

You can skip this step and put your own JPG, PNG, or WebP images into `covers/` instead.

### 5. Create the wallpaper

```powershell
python make_wallpaper.py
```

The generated image is saved as `wallpaper.png` in the project folder. The script uses the settings near the top of `make_wallpaper.py` unless you override its command-line options.

## Linux and macOS

The scripts use Python and Pillow, so the command-line tools can also be run on Linux and macOS. Install Python 3.10 or newer, then open a terminal in the project folder and run:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp games.example.txt games.txt
python download_covers.py
python make_wallpaper.py
```

The download step is optional if you already have images in `covers/`.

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

The current project is a pair of command-line scripts. The planned next stage is a desktop interface where people can choose a source folder, enter game titles, adjust collage settings, preview the result, and save it to a chosen location.

The longer-term goal is to distribute app bundles for Windows, Linux, and macOS so people do not have to install Python or project dependencies by hand. Packaging, signing, and platform permission prompts have not been implemented yet. A finished app should explain what it downloads, where it stores files, and why the operating system may display a security or permission prompt.

Movie artwork could be considered later as another type of input. The current downloader and example list are for games only.

## Artwork and trademarks

This repository contains project code and a short example list of game titles. Cover art, other game imagery, titles, logos, and trademarks belong to their respective rights holders. This project's license does not grant rights to those materials. Check the applicable rights and source terms before downloading, using, or sharing artwork. Users are responsible for the material they choose to use.

## Code license

The code is covered by the custom non-commercial attribution license in [LICENSE](LICENSE). It requires crediting the author, linking to the project, and keeping the same terms when redistributing derivatives. This is a source-available license, not a standard open-source license.
