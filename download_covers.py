#!/usr/bin/env python3
"""
Downloads vertical game covers from Steam's public Store API.

Usage:
    python download_covers.py

The script creates:
    covers/              downloaded images
    download_report.csv  results
    games.txt            editable game list (on first run)

You can edit games.txt and run the script again.
Existing files are skipped.

Notes:
- Steam's public Store search is used. No API key is required.
- Some very old games are not on Steam. Those are reported as "not_found".
- A later version can add SteamGridDB/IGDB as fallback sources.
"""

from __future__ import annotations

import argparse
import csv
import re
import time
from pathlib import Path

import requests

BASE_DIR = Path(__file__).resolve().parent
COVERS_DIR = BASE_DIR / "covers"
GAMES_FILE = BASE_DIR / "games.txt"
REPORT_FILE = BASE_DIR / "download_report.csv"

# Starter list: a broad selection of influential/popular games across roughly four decades.
# Edit games.txt freely after the first run.
DEFAULT_GAMES = [
    # 1990-1994
    "Doom",
    "Wolfenstein 3D",

    # 1995-1999
    "Half-Life",
    "Fallout 2",
    "Quake III Arena",
    "Duke Nukem 3D",
    "Quake",
    "Tomb Raider",

    # 2000-2004
    "The Sims",
    "Grand Theft Auto: San Andreas",
    "Counter-Strike",
    "Max Payne",
    "Call of Duty",
    "DOOM 3",
    "Black & White",

    # 2004-2009
    "Half-Life 2",
    "Portal",
    "BioShock",
    "Mass Effect",
    "Dragon Age: Origins",
    "Fallout: New Vegas",
    "Left 4 Dead",
    "Dead Space",
    "Assassin's Creed II",
    "Grand Theft Auto IV",
    "Mirror's Edge",
    "Need for Speed: Most Wanted",
    "Crysis",

    # 2010-2014
    "The Elder Scrolls V: Skyrim Special Edition",
    "Portal 2",
    "BioShock Infinite",
    "Far Cry 3",
    "Hotline Miami",
    "The Stanley Parable",
    "Don't Starve",
    "Grand Theft Auto V",
    "The Last of Us",
    "Alien: Isolation",
    "Battlefield 3",
    "Heavy Rain",
    "Metro 2033",
    "The Banner Saga",
    "This War of Mine",
    "Wolfenstein: The New Order",
    "The Wolf Among Us",
    "Super Meat Boy",
    "Red Dead Redemption",
    "Divinity: Original Sin",
    "The Binding of Isaac: Rebirth",
    "Papers, Please",
    "The Stanley Parable",

    # 2015-2019
    "The Witcher 3: Wild Hunt",
    "Dark Souls III",
    "DOOM",
    "Hollow Knight",
    "Cuphead",
    "Stardew Valley",
    "NieR:Automata",
    "Red Dead Redemption 2",
    "God of War",
    "Resident Evil 7",
    "Disco Elysium",
    "A Plague Tale: Innocence",
    "Frostpunk",
    "Unravel",
    "Metal Gear Solid V: The Phantom Pain",
    "Monster Hunter: World",
    "The Sims 4",

    # 2020-2026
    "Half-Life: Alyx",
    "Detroit: Become Human",
    "Baldur's Gate 3",
    "Elden Ring",
    "Cyberpunk 2077",
    "Hades II",
    "Horizon Forbidden West",
    "Ghost of Tsushima",
    "Resident Evil 4",
    "It Takes Two",
    "Stray",
    "Valheim",
    "Dredge",
    "Lies of P",
    "Black Myth: Wukong",
    "Clair Obscur: Expedition 33",
    "Forza Horizon 5",
    "DEATH STRANDING DIRECTOR'S CUT",
    "Alone in the Dark",
    "Marvel’s Spider-Man",
    "Starfield",
    "Dispatch",

    # Others
    "Beyond Two Souls",
    "Call of Duty: Black Ops",
    "Cossacks 3",
    "Far Cry 5",
    "Ghost Recon: Wildlands",
    "Mortal Kombat 11",
    "Hogwart's Legacy",
    "Metro: Last Light",
    "Metro: Exodus",
    "Middle-earth: Shadow of Mordor",
    "Need for Speed: Heat",
    "Ori and the Will of the Wisps",
    "Rise of the Tomb Raider",
    "RoboCop: Rogue City",
    "Star Wars Jedi: Fallen Order",
    "To the Moon",
    "Watch Dogs 2",
    "Alan Wake",
    "Alice: Madness Returns",
    "Assassins Creed: Origins",
    "Battletoads",
    "Call of Duty 4: Modern Warfare (2007)",
    "Call of Duty: Modern Warfare 2 (2009)",
    "GRIS",
    "L.A. Noire",
    "Limbo",
    "Outlast",
    "Return to Castle Wolfenstein",
    "Rise of the Tomb Raider",
    "Rise of Nations: Extended Edition",
    "Star Wars Battlefront",
    "The Long Dark",
    "Hellblade: Senua's Sacrifice",
    "Uncharted: Legacy of Thieves Collection",
    "Viewfinder",
    "INDIKA",
    "COCOON",
    "Jusant",
    "Until Dawn",
    "Cult of the Lamb",
    "Pentiment",
    "Indiana Jones and the Great Circle",
    "Bodycam",
    "Call of Duty®: Black Ops Cold War",
    "Crimson Desert Enhanced",
    "SILENT HILL 2",
    "Hollow Knight: Silksong",
]

HEADERS = {
    "User-Agent": "GameCoverDownloader/1.0 (personal wallpaper project)"
}

def safe_filename(name: str) -> str:
    name = re.sub(r'[<>:"/\\|?*]', "_", name)
    name = re.sub(r"\s+", " ", name).strip()
    return name[:180]

def make_games_file() -> None:
    if GAMES_FILE.exists():
        return
    GAMES_FILE.write_text("\n".join(DEFAULT_GAMES) + "\n", encoding="utf-8")
    print(f"Created {GAMES_FILE.name}. You can edit this list before running again.")

def load_games() -> list[str]:
    lines = GAMES_FILE.read_text(encoding="utf-8").splitlines()
    result = []
    seen = set()
    for line in lines:
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        key = line.casefold()
        if key not in seen:
            seen.add(key)
            result.append(line)
    return result

def search_steam(game_name: str) -> dict | None:
    url = "https://store.steampowered.com/api/storesearch/"
    params = {"term": game_name, "cc": "us", "l": "english"}
    r = requests.get(url, params=params, headers=HEADERS, timeout=20)
    r.raise_for_status()
    data = r.json()
    items = data.get("items") or []
    if not items:
        return None

    # Only accept a title that matches the requested name after punctuation is removed.
    normalized = re.sub(r"[^a-z0-9]+", " ", game_name.casefold()).strip()
    for item in items:
        title = re.sub(r"[^a-z0-9]+", " ", item.get("name", "").casefold()).strip()
        if title == normalized:
            return item

    return None

def cover_url(appid: int) -> str:
    # Steam's library vertical image is convenient for a collage.
    return f"https://cdn.cloudflare.steamstatic.com/steam/apps/{appid}/library_600x900_2x.jpg"

def download_one(game_name: str, covers_dir: Path | None = None) -> tuple[str, str, str]:
    try:
        result = search_steam(game_name)
        if not result:
            return game_name, "not_found", ""

        appid = int(result["id"])
        steam_name = result.get("name", game_name)
        url = cover_url(appid)

        filename = f"{safe_filename(game_name)}.jpg"
        target = (covers_dir or COVERS_DIR) / filename

        try:
            relative_path = str(target.relative_to(BASE_DIR))
        except ValueError:
            relative_path = str(target)

        if target.exists() and target.stat().st_size > 10_000:
            return game_name, "exists", relative_path

        r = requests.get(url, headers=HEADERS, timeout=30)
        if r.status_code != 200 or len(r.content) < 10_000:
            return game_name, "cover_unavailable", url

        target.write_bytes(r.content)
        return game_name, f"downloaded:{steam_name}", relative_path

    except requests.RequestException as e:
        return game_name, f"network_error:{e.__class__.__name__}", ""
    except Exception as e:
        return game_name, f"error:{e.__class__.__name__}", ""


def download_games(
    games: list[str],
    covers_dir: Path,
    report_file: Path,
    progress_callback=None,
) -> list[tuple[str, str, str]]:
    """Download covers for the supplied titles and write a CSV report."""
    covers_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    for index, game in enumerate(games, 1):
        name, status, path = download_one(game, covers_dir)
        rows.append((name, status, path))
        if progress_callback:
            progress_callback(index, len(games), name, status)
        time.sleep(0.25)

    report_file.parent.mkdir(parents=True, exist_ok=True)
    with report_file.open("w", newline="", encoding="utf-8-sig") as report:
        writer = csv.writer(report)
        writer.writerow(["requested_game", "status", "file_or_url"])
        writer.writerows(rows)
    return rows

def main() -> None:
    global COVERS_DIR, GAMES_FILE, REPORT_FILE

    parser = argparse.ArgumentParser(description="Download game covers from Steam.")
    parser.add_argument("--games", type=Path, default=GAMES_FILE, help="Text file with one game title per line.")
    parser.add_argument("--covers", type=Path, default=COVERS_DIR, help="Directory for downloaded cover images.")
    parser.add_argument("--report", type=Path, default=REPORT_FILE, help="CSV path for the download report.")
    args = parser.parse_args()

    GAMES_FILE = args.games.resolve()
    COVERS_DIR = args.covers.resolve()
    REPORT_FILE = args.report.resolve()
    if not GAMES_FILE.exists() and GAMES_FILE == BASE_DIR / "games.txt":
        make_games_file()
    elif not GAMES_FILE.exists():
        parser.error(f"Game list not found: {GAMES_FILE}")

    games = load_games()
    print(f"Games in list: {len(games)}")
    print(f"Destination: {COVERS_DIR}")
    print()

    def report_progress(index, total, game, status):
        print(f"[{index:03}/{total:03}] {game} ... {status}")
    rows = download_games(games, COVERS_DIR, REPORT_FILE, report_progress)

    downloaded = sum(s.startswith("downloaded:") for _, s, _ in rows)
    existing = sum(s == "exists" for _, s, _ in rows)
    missing = sum(s == "not_found" for _, s, _ in rows)
    unavailable = sum(s == "cover_unavailable" for _, s, _ in rows)

    print("\nDone.")
    print(f"Downloaded: {downloaded}")
    print(f"Already existed: {existing}")
    print(f"Not found on Steam: {missing}")
    print(f"Cover unavailable: {unavailable}")
    print(f"Report: {REPORT_FILE}")

if __name__ == "__main__":
    main()
