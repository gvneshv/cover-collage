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

import csv
import re
import time
from pathlib import Path
from urllib.parse import quote

import requests

BASE_DIR = Path(__file__).resolve().parent
COVERS_DIR = BASE_DIR / "covers"
GAMES_FILE = BASE_DIR / "games.txt"
REPORT_FILE = BASE_DIR / "download_report.csv"

# Starter list: a broad selection of influential/popular games across roughly four decades.
# Edit games.txt freely after the first run.
DEFAULT_GAMES = [
    # 1980s
    "Super Mario Bros.",
    "The Legend of Zelda",
    "Tetris",
    "Metroid",
    "Mega Man 2",
    "Castlevania III: Dracula's Curse",
    "Final Fantasy",
    "Dragon Quest III",
    "Prince of Persia",
    "SimCity",
    "Ultima IV: Quest of the Avatar",
    "Maniac Mansion",
    "Pool of Radiance",

    # 1990-1994
    "Super Mario World",
    "The Legend of Zelda: A Link to the Past",
    "Street Fighter II",
    "Sonic the Hedgehog 2",
    "Civilization",
    "Doom",
    "Doom II",
    "System Shock",
    "X-COM: UFO Defense",
    "SimCity 2000",
    "Warcraft: Orcs & Humans",
    "Myst",
    "Final Fantasy VI",
    "Star Fox",
    "Mortal Kombat II",
    "The Elder Scrolls: Arena",

    # 1995-1999
    "Chrono Trigger",
    "Super Mario 64",
    "The Legend of Zelda: Ocarina of Time",
    "Final Fantasy VII",
    "Metal Gear Solid",
    "Half-Life",
    "StarCraft",
    "Diablo",
    "Diablo II",
    "Fallout",
    "Fallout 2",
    "Baldur's Gate",
    "Planescape: Torment",
    "Thief: The Dark Project",
    "Quake",
    "Quake III Arena",
    "Unreal Tournament",
    "Age of Empires II",
    "Homeworld",
    "System Shock 2",
    "Silent Hill",
    "Resident Evil 2",
    "Pokémon Red",
    "GoldenEye 007",

    # 2000-2004
    "The Sims",
    "The Elder Scrolls III: Morrowind",
    "Grand Theft Auto III",
    "Grand Theft Auto: Vice City",
    "Grand Theft Auto: San Andreas",
    "Warcraft III: Reign of Chaos",
    "World of Warcraft",
    "Counter-Strike",
    "Max Payne",
    "Deus Ex",
    "Baldur's Gate II: Shadows of Amn",
    "Neverwinter Nights",
    "Star Wars: Knights of the Old Republic",
    "The Legend of Zelda: The Wind Waker",
    "Metroid Prime",
    "Halo: Combat Evolved",
    "Prince of Persia: The Sands of Time",
    "Beyond Good & Evil",
    "Viewtiful Joe",
    "Need for Speed: Underground",

    # 2004-2009
    "Half-Life 2",
    "Portal",
    "World of Warcraft: The Burning Crusade",
    "The Elder Scrolls IV: Oblivion",
    "F.E.A.R.",
    "BioShock",
    "Mass Effect",
    "Mass Effect 2",
    "Dragon Age: Origins",
    "Fallout 3",
    "Fallout: New Vegas",
    "Call of Duty 4: Modern Warfare",
    "Left 4 Dead",
    "Left 4 Dead 2",
    "Team Fortress 2",
    "Dead Space",
    "Batman: Arkham Asylum",
    "Assassin's Creed II",
    "Grand Theft Auto IV",
    "Red Faction: Guerrilla",
    "Mirror's Edge",
    "Minecraft",
    "World of Goo",
    "Braid",

    # 2010-2014
    "The Elder Scrolls V: Skyrim",
    "The Witcher 2: Assassins of Kings",
    "Dark Souls",
    "Dark Souls II",
    "Portal 2",
    "Mass Effect 3",
    "BioShock Infinite",
    "Dishonored",
    "XCOM: Enemy Unknown",
    "Far Cry 3",
    "Hotline Miami",
    "FTL: Faster Than Light",
    "Papers, Please",
    "The Stanley Parable",
    "Civilization V",
    "Terraria",
    "Don't Starve",
    "Dota 2",
    "The Walking Dead",
    "Journey",
    "The Last of Us",

    # 2015-2019
    "The Witcher 3: Wild Hunt",
    "Bloodborne",
    "Dark Souls III",
    "DOOM",
    "DOOM Eternal",
    "Overwatch",
    "Hades",
    "Hollow Knight",
    "Celeste",
    "Undertale",
    "Cuphead",
    "Inside",
    "Firewatch",
    "Stardew Valley",
    "Divinity: Original Sin 2",
    "NieR:Automata",
    "Persona 5",
    "Red Dead Redemption 2",
    "God of War",
    "Death Stranding",
    "Sekiro: Shadows Die Twice",
    "Resident Evil 7",
    "Resident Evil 2",
    "Subnautica",
    "Outer Wilds",
    "Disco Elysium",
    "Control",
    "Monster Hunter: World",
    "Titanfall 2",

    # 2020-2026
    "Half-Life: Alyx",
    "Baldur's Gate 3",
    "Elden Ring",
    "Cyberpunk 2077",
    "Hades",
    "Hades II",
    "God of War Ragnarök",
    "Horizon Forbidden West",
    "Ghost of Tsushima",
    "Resident Evil Village",
    "Resident Evil 4",
    "Deathloop",
    "It Takes Two",
    "Stray",
    "Valheim",
    "Vampire Survivors",
    "Dave the Diver",
    "Dredge",
    "Lies of P",
    "Alan Wake 2",
    "Helldivers 2",
    "Black Myth: Wukong",
    "Balatro",
    "Metaphor: ReFantazio",
    "Astro Bot",
    "Clair Obscur: Expedition 33",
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

    # Prefer an exact-ish title match.
    normalized = re.sub(r"[^a-z0-9]+", " ", game_name.lower()).strip()
    best = items[0]
    for item in items:
        title = re.sub(r"[^a-z0-9]+", " ", item.get("name", "").lower()).strip()
        if title == normalized:
            best = item
            break

    return best

def cover_url(appid: int) -> str:
    # Steam's library vertical image is convenient for a collage.
    return f"https://cdn.cloudflare.steamstatic.com/steam/apps/{appid}/library_600x900_2x.jpg"

def download_one(game_name: str) -> tuple[str, str, str]:
    try:
        result = search_steam(game_name)
        if not result:
            return game_name, "not_found", ""

        appid = int(result["id"])
        steam_name = result.get("name", game_name)
        url = cover_url(appid)

        filename = f"{safe_filename(game_name)}.jpg"
        target = COVERS_DIR / filename

        if target.exists() and target.stat().st_size > 10_000:
            return game_name, "exists", str(target.relative_to(BASE_DIR))

        r = requests.get(url, headers=HEADERS, timeout=30)
        if r.status_code != 200 or len(r.content) < 10_000:
            return game_name, "cover_unavailable", url

        target.write_bytes(r.content)
        return game_name, f"downloaded:{steam_name}", str(target.relative_to(BASE_DIR))

    except requests.RequestException as e:
        return game_name, f"network_error:{e.__class__.__name__}", ""
    except Exception as e:
        return game_name, f"error:{e.__class__.__name__}", ""

def main() -> None:
    COVERS_DIR.mkdir(exist_ok=True)
    make_games_file()
    games = load_games()

    print(f"Games in list: {len(games)}")
    print(f"Destination: {COVERS_DIR}")
    print()

    rows = []
    for i, game in enumerate(games, 1):
        print(f"[{i:03}/{len(games):03}] {game} ... ", end="", flush=True)
        name, status, path = download_one(game)
        print(status)
        rows.append((name, status, path))
        time.sleep(0.25)

    with REPORT_FILE.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["requested_game", "status", "file_or_url"])
        writer.writerows(rows)

    downloaded = sum(s.startswith("downloaded:") for _, s, _ in rows)
    existing = sum(s == "exists" for _, s, _ in rows)
    missing = sum(s == "not_found" for _, s, _ in rows)
    unavailable = sum(s == "cover_unavailable" for _, s, _ in rows)

    print("\nDone.")
    print(f"Downloaded: {downloaded}")
    print(f"Already existed: {existing}")
    print(f"Not found on Steam: {missing}")
    print(f"Cover unavailable: {unavailable}")
    print(f"Report: {REPORT_FILE.name}")

if __name__ == "__main__":
    main()
