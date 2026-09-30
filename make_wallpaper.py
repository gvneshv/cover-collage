#!/usr/bin/env python3
"""
Creates a diagonal game-cover wallpaper from images in ./covers.

Install:
    pip install pillow

Run:
    python make_wallpaper.py

All important layout options are in CONFIG below.
"""

from __future__ import annotations

import math
import random
from pathlib import Path

from PIL import Image, ImageEnhance, ImageFilter

BASE_DIR = Path(__file__).resolve().parent
COVERS_DIR = BASE_DIR / "covers"
OUTPUT = BASE_DIR / "wallpaper.png"

# ============================================================
# CONFIGURATION
# ============================================================

CONFIG = {
    # Final wallpaper size.
    "width": 3840,
    "height": 2160,

    # "bottom_left_to_top_right" is the requested diagonal.
    # Other useful choices:
    #   "bottom_right_to_top_left"
    #   "top_left_to_bottom_right"
    #   "top_right_to_bottom_left"
    "direction": "bottom_left_to_top_right",

    # Distance between neighboring cover cells, in pixels.
    # Larger = more empty space.
    "gap": 22,

    # Normal cover height. Width is calculated from each image's aspect ratio.
    "cover_height": 430,

    # Layout modes:
    #   "normal"     = all covers approximately the same size
    #   "large"      = some covers are substantially larger
    #   "mixed"      = random mix of normal and large covers
    "cover_mode": "normal",

    # Probability that a cover becomes large in "large"/"mixed" mode.
    "large_cover_probability": 0.18,

    # Large covers are multiplied by this factor.
    "large_scale": 1.55,

    # Maximum number of large covers.
    "max_large_covers": 12,

    # "none" = no darkening.
    # "uniform" = every cover gets the same dark overlay.
    # "edge" = image gets slightly darker toward the outer edges.
    "darkening": "none",

    # Used for "uniform" and "edge". 0.0 = no darkening, 1.0 = black.
    "darkening_strength": 0.18,

    # Background behind the covers. RGB.
    "background": (10, 10, 12),

    # Scale factor used while rotating each diagonal row.
    # 0 = horizontal rows; higher values create a stronger diagonal.
    # For the requested diagonal, 0.28-0.50 usually looks good.
    "diagonal_slope": 0.38,

    # Slight random size variation for normal covers.
    "size_variation": 0.05,

    # Deterministic random layout. Change this number for another arrangement.
    "random_seed": 42,

    # Randomly shuffle cover order before placement.
    "shuffle": True,

    # If True, the image is blurred very slightly before darkening.
    # Usually leave False.
    "soften": False,
    "soften_radius": 0.35,
}

# ============================================================
# IMPLEMENTATION
# ============================================================

SUPPORTED = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}

def load_images() -> list[Image.Image]:
    files = sorted(
        p for p in COVERS_DIR.iterdir()
        if p.is_file() and p.suffix.lower() in SUPPORTED
    )
    if not files:
        raise SystemExit(
            f"No images found in {COVERS_DIR}. Run download_covers.py first."
        )

    images = []
    for p in files:
        try:
            img = Image.open(p).convert("RGB")
            img.info["source_name"] = p.name
            images.append(img)
        except Exception as e:
            print(f"Skipping {p.name}: {e}")

    return images

def resize_cover(img: Image.Image, target_height: int, scale: float) -> Image.Image:
    target_height = max(50, int(target_height * scale))
    ratio = img.width / img.height
    target_width = max(30, int(target_height * ratio))
    return img.resize((target_width, target_height), Image.Resampling.LANCZOS)

def rounded_mask(size: tuple[int, int], radius: int = 8) -> Image.Image:
    from PIL import ImageDraw
    mask = Image.new("L", size, 0)
    draw = ImageDraw.Draw(mask)
    draw.rounded_rectangle(
        (0, 0, size[0] - 1, size[1] - 1),
        radius=radius,
        fill=255,
    )
    return mask

def darken_uniform(img: Image.Image, strength: float) -> Image.Image:
    factor = max(0.0, min(1.0, 1.0 - strength))
    return ImageEnhance.Brightness(img).enhance(factor)

def darken_edge(img: Image.Image, strength: float) -> Image.Image:
    # Darken more strongly near the image edges.
    import numpy as np

    arr = np.asarray(img).astype("float32") / 255.0
    h, w = arr.shape[:2]

    yy, xx = np.mgrid[0:h, 0:w]
    nx = np.abs((xx / max(w - 1, 1)) * 2 - 1)
    ny = np.abs((yy / max(h - 1, 1)) * 2 - 1)
    edge = np.maximum(nx, ny)
    multiplier = 1.0 - strength * (edge ** 1.7)

    arr *= multiplier[..., None]
    return Image.fromarray((arr.clip(0, 1) * 255).astype("uint8"), "RGB")

def process_cover(img: Image.Image) -> Image.Image:
    mode = CONFIG["darkening"]
    strength = CONFIG["darkening_strength"]

    if CONFIG["soften"]:
        img = img.filter(ImageFilter.GaussianBlur(CONFIG["soften_radius"]))

    if mode == "uniform":
        img = darken_uniform(img, strength)
    elif mode == "edge":
        img = darken_edge(img, strength)
    elif mode != "none":
        raise ValueError("darkening must be: none, uniform, or edge")

    return img

def make_layout(images: list[Image.Image]) -> list[tuple[Image.Image, float, float]]:
    rng = random.Random(CONFIG["random_seed"])

    if CONFIG["shuffle"]:
        rng.shuffle(images)

    mode = CONFIG["cover_mode"]
    if mode not in {"normal", "large", "mixed"}:
        raise ValueError("cover_mode must be: normal, large, or mixed")

    large_indices = set()
    if mode == "large":
        candidates = list(range(len(images)))
        rng.shuffle(candidates)
        count = min(CONFIG["max_large_covers"], max(1, len(images) // 6))
        large_indices.update(candidates[:count])
    elif mode == "mixed":
        candidates = list(range(len(images)))
        rng.shuffle(candidates)
        for i in candidates:
            if len(large_indices) >= CONFIG["max_large_covers"]:
                break
            if rng.random() < CONFIG["large_cover_probability"]:
                large_indices.add(i)

    covers = []
    for i, img in enumerate(images):
        scale = 1.0

        if i in large_indices:
            scale = CONFIG["large_scale"]
        elif CONFIG["size_variation"] > 0:
            v = CONFIG["size_variation"]
            scale *= rng.uniform(1.0 - v, 1.0 + v)

        covers.append((process_cover(img), scale))

    # Create enough rows to cover the diagonal composition.
    # Each row is a horizontal sequence;
    # its whole center is shifted vertically as x increases, producing the requested diagonal flow.
    normal_h = CONFIG["cover_height"]
    avg_w = normal_h * 0.67
    gap = CONFIG["gap"]

    row_height = normal_h + gap
    num_rows = math.ceil(CONFIG["height"] / row_height) + 8
    items_per_row = math.ceil(CONFIG["width"] / (avg_w + gap)) + 8

    placed = []
    idx = 0

    slope = CONFIG["diagonal_slope"]

    for row in range(-4, num_rows):
        y_base = row * row_height - normal_h
        for col in range(-5, items_per_row):
            if idx >= len(covers):
                # Reuse covers if necessary so the wallpaper is filled.
                idx = 0

            img, scale = covers[idx]
            idx += 1

            # Reuse image objects safely.
            img = img.copy()
            img = resize_cover(img, normal_h, scale)

            x = col * (img.width + gap)

            # Direction is implemented as a sign on the row slope.
            # Positive slope makes rows rise visually toward the right.
            diagonal_y = y_base - slope * x

            # Offset alternating rows slightly for a more organic collage.
            if row % 2:
                diagonal_y += (img.height + gap) * 0.32

            placed.append((img, x, diagonal_y))

    direction = CONFIG["direction"]
    if direction == "bottom_left_to_top_right":
        # Already correct.
        pass
    elif direction == "bottom_right_to_top_left":
        for i, (img, x, y) in enumerate(placed):
            placed[i] = (img, CONFIG["width"] - x - img.width, y)
    elif direction == "top_left_to_bottom_right":
        for i, (img, x, y) in enumerate(placed):
            placed[i] = (img, x, CONFIG["height"] - y - img.height)
    elif direction == "top_right_to_bottom_left":
        for i, (img, x, y) in enumerate(placed):
            placed[i] = (
                img,
                CONFIG["width"] - x - img.width,
                CONFIG["height"] - y - img.height,
            )
    else:
        raise ValueError(
            "direction must be bottom_left_to_top_right, "
            "bottom_right_to_top_left, top_left_to_bottom_right, "
            "or top_right_to_bottom_left"
        )

    return placed

def create_wallpaper() -> None:
    images = load_images()

    canvas = Image.new(
        "RGB",
        (CONFIG["width"], CONFIG["height"]),
        CONFIG["background"],
    )

    placements = make_layout(images)

    # Paste only the visible portion. This keeps memory usage reasonable.
    mask_cache = {}

    for img, x, y in placements:
        if x >= CONFIG["width"] or y >= CONFIG["height"]:
            continue
        if x + img.width <= 0 or y + img.height <= 0:
            continue

        left = max(0, int(-x))
        top = max(0, int(-y))
        right = min(img.width, CONFIG["width"] - int(x))
        bottom = min(img.height, CONFIG["height"] - int(y))

        if right <= left or bottom <= top:
            continue

        crop = img.crop((left, top, right, bottom))

        key = crop.size
        if key not in mask_cache:
            mask_cache[key] = rounded_mask(key, radius=8)
        mask = mask_cache[key]

        canvas.paste(crop, (max(0, int(x)), max(0, int(y))), mask)

    canvas.save(OUTPUT, "PNG", optimize=True)
    print(f"Created: {OUTPUT}")
    print(f"Size: {CONFIG['width']} x {CONFIG['height']}")
    print(f"Covers used: {len(images)}")
    print(f"Direction: {CONFIG['direction']}")
    print(f"Gap: {CONFIG['gap']} px")
    print(f"Mode: {CONFIG['cover_mode']}")
    print(f"Darkening: {CONFIG['darkening']}")

if __name__ == "__main__":
    create_wallpaper()
