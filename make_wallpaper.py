import argparse
import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter


# ============================================================
# CONFIG
# ============================================================

CONFIG = {
    # --------------------------------------------------------
    # Final output
    # --------------------------------------------------------
    "width": 3840,
    "height": 2160,
    "output": "wallpaper.png",

    # --------------------------------------------------------
    # Initial layout
    #
    # This is the layout BEFORE the whole collage is rotated.
    #
    # Options:
    #   "horizontal" -> horizontal rows
    #   "vertical"   -> vertical columns
    # --------------------------------------------------------
    "layout_direction": "horizontal",

    # --------------------------------------------------------
    # Rotation of the WHOLE finished collage
    #
    # None = automatically use diagonal_slope
    #
    # Examples:
    #   0   = no rotation
    #   20  = 20 degrees
    #   50  = 50 degrees
    #   -50 = opposite direction
    # --------------------------------------------------------
    "rotation_angle": -50,

    # Used only when rotation_angle = None.
    #
    # Example:
    #   0.38 -> approximately 20.8 degrees
    # --------------------------------------------------------
    "diagonal_slope": 0.38,

    # --------------------------------------------------------
    # Spacing between covers in the ORIGINAL collage
    #
    # This now really means the physical gap between covers.
    # --------------------------------------------------------
    "gap": 0,

    # --------------------------------------------------------
    # Cover size
    # --------------------------------------------------------
    "cover_height": 300,

    # Options:
    #   "normal"
    #   "large"
    #   "mixed"
    # --------------------------------------------------------
    "cover_mode": "normal",

    # Used only with "mixed".
    "large_cover_probability": 0.18,

    # Multiplier for large covers.
    "large_scale": 1.55,

    # Maximum number of large covers.
    # None = unlimited.
    "max_large_covers": 12,

    # Random size variation.
    # 0.05 = +/-5%.
    "size_variation": 0.05,

    # --------------------------------------------------------
    # If there are not enough covers to fill the intermediate canvas, repeat them.
    #
    # True  = completely fill the collage
    # False = leave background where covers run out
    # --------------------------------------------------------
    "repeat_covers": True,

    # --------------------------------------------------------
    # Canvas margin to have enough space for rotation.
    # The left just gets cut off.
    # --------------------------------------------------------
    "canvas_margin": 700,

    # --------------------------------------------------------
    # Cover darkening
    #
    # Options:
    #   "none"
    #   "uniform"
    #   "edge"
    # --------------------------------------------------------
    "cover_darkening": "none",
    "cover_darkening_strength": 0.18,

    # --------------------------------------------------------
    # Final image darkening
    #
    # Applied AFTER rotation and crop.
    #
    # Options:
    #   "none"
    #   "uniform"
    #   "edge"
    #   "corners"
    # --------------------------------------------------------
    "final_darkening": "corners",
    "final_darkening_strength": 0.90,

    # --------------------------------------------------------
    # Size of the darkened area near each corner. 
    # 0.03 = approximately 3%
    # 0.05 = approximately 5%
    # 0.08 = approximately 8%
    # 0.10 = approximately 10%
    # --------------------------------------------------------
    "corner_radius": 0.45,

    # --------------------------------------------------------
    # Background
    # --------------------------------------------------------
    "background": (10, 10, 12),

    # --------------------------------------------------------
    # Optional image softening
    # --------------------------------------------------------
    "soften": False,
    "soften_radius": 0.35,

    # --------------------------------------------------------
    # Randomness
    # --------------------------------------------------------
    "random_seed": 42,
    "shuffle": True,
}


# ============================================================
# PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent
COVERS_DIR = BASE_DIR / "covers"
OUTPUT_PATH = BASE_DIR / CONFIG["output"]


# ============================================================
# ROTATION
# ============================================================

def get_rotation_angle():
    """
    Return the final rotation angle in degrees.
    """

    if CONFIG["rotation_angle"] is not None:
        return float(CONFIG["rotation_angle"])

    return math.degrees(
        math.atan(CONFIG["diagonal_slope"])
    )


def calculate_intermediate_size():
    """
    Calculate the size of the intermediate canvas.

    We need enough source material so that after rotating the whole collage,
    the desired output rectangle can be cropped from the center without exposing the background.

    This is based on the bounding box of the output rectangle transformed back through the rotation.
    """

    output_width = CONFIG["width"]
    output_height = CONFIG["height"]

    angle = math.radians(
        abs(get_rotation_angle())
    )

    cos_a = abs(math.cos(angle))
    sin_a = abs(math.sin(angle))

    intermediate_width = (
    output_width * cos_a
    + output_height * sin_a
    + 2 * CONFIG["canvas_margin"]
    )

    intermediate_height = (
    output_width * sin_a
    + output_height * cos_a
    + 2 * CONFIG["canvas_margin"]
    )

    return (
        math.ceil(intermediate_width),
        math.ceil(intermediate_height),
    )


# ============================================================
# DARKENING
# ============================================================

def apply_darkening(img, mode, strength):
    """
    Apply darkening to an image.

    mode:
        none
        uniform
        edge
        corners
    """

    if mode == "none" or strength <= 0:
        return img

    strength = max(
        0.0,
        min(1.0, float(strength)),
    )

    if mode == "uniform":
        factor = 1.0 - strength

        return ImageEnhance.Brightness(
            img
        ).enhance(factor)

    if mode == "edge":

        arr = np.asarray(
            img
        ).astype(np.float32)

        h, w = arr.shape[:2]

        y, x = np.ogrid[:h, :w]

        cx = (w - 1) / 2.0
        cy = (h - 1) / 2.0

        dx = (x - cx) / max(cx, 1)
        dy = (y - cy) / max(cy, 1)

        distance = np.sqrt(
            dx * dx + dy * dy
        )

        distance = np.clip(
            distance,
            0.0,
            1.0,
        )

        darkening = (
            1.0
            - strength * distance
        )

        arr *= darkening[..., None]

        arr = np.clip(
            arr,
            0,
            255,
        ).astype(np.uint8)

        return Image.fromarray(
            arr,
            "RGB",
        )

    if mode == "corners":

        arr = np.asarray(
            img
        ).astype(np.float32)

        h, w = arr.shape[:2]

        # ----------------------------------------------------
        # Radius is a fraction of the image dimensions.
        #
        # Example:
        # 0.06 -> corner zone is about 6%
        # ----------------------------------------------------

        radius = max(
            0.0001,
            float(CONFIG["corner_radius"]),
        )

        radius_x = w * radius
        radius_y = h * radius

        # ----------------------------------------------------
        # Coordinates normalized to image size.
        # ----------------------------------------------------

        y, x = np.ogrid[:h, :w]

        # Distance from each pixel to the nearest corner.
        #
        # For every pixel we calculate its distance to all four corners and use the smallest one.
        # ----------------------------------------------------

        d_top_left = np.sqrt(
            (x / radius_x) ** 2
            + (y / radius_y) ** 2
        )

        d_top_right = np.sqrt(
            ((w - 1 - x) / radius_x) ** 2
            + (y / radius_y) ** 2
        )

        d_bottom_left = np.sqrt(
            (x / radius_x) ** 2
            + ((h - 1 - y) / radius_y) ** 2
        )

        d_bottom_right = np.sqrt(
            ((w - 1 - x) / radius_x) ** 2
            + ((h - 1 - y) / radius_y) ** 2
        )

        distance = np.minimum.reduce(
            [
                d_top_left,
                d_top_right,
                d_bottom_left,
                d_bottom_right,
            ]
        )

        # ----------------------------------------------------
        # Convert distance into a smooth falloff.
        #
        # distance = 0 -> maximum darkening
        # distance = 1 -> no darkening
        # distance > 1 -> no darkening
        # ----------------------------------------------------

        factor = np.clip(
            1.0 - distance,
            0.0,
            1.0,
        )

        # Smoothstep.
        #
        # This makes the transition much softer than a simple linear gradient.
        factor = (
            factor
            * factor
            * (3.0 - 2.0 * factor)
        )

        darkening = (
            1.0
            - strength * factor
        )

        arr *= darkening[..., None]

        arr = np.clip(
            arr,
            0,
            255,
        ).astype(np.uint8)

        return Image.fromarray(
            arr,
            "RGB"
        )

    raise ValueError(
        f"Unknown darkening mode: {mode}"
    )


# ============================================================
# COVER PREPARATION
# ============================================================

def choose_scale(rng, large_count):
    """
    Select the size multiplier for a cover.
    """

    mode = CONFIG["cover_mode"]

    if mode == "normal":
        scale = 1.0

    elif mode == "large":
        scale = CONFIG["large_scale"]

    elif mode == "mixed":

        can_make_large = (
            CONFIG["max_large_covers"] is None
            or large_count
            < CONFIG["max_large_covers"]
        )

        if (
            can_make_large
            and rng.random()
            < CONFIG["large_cover_probability"]
        ):
            scale = CONFIG["large_scale"]
        else:
            scale = 1.0

    else:
        raise ValueError(
            "cover_mode must be "
            "'normal', 'large' or 'mixed'"
        )

    variation = CONFIG["size_variation"]

    if variation > 0:
        scale *= rng.uniform(
            1.0 - variation,
            1.0 + variation,
        )

    return scale


def prepare_cover(path, scale):
    """
    Load and resize one cover.
    """

    with Image.open(path) as source:

        img = source.convert("RGB")

    original_width, original_height = (
        img.size
    )

    target_height = max(
        1,
        int(
            CONFIG["cover_height"]
            * scale
        ),
    )

    target_width = max(
        1,
        int(
            original_width
            * target_height
            / original_height
        ),
    )

    img = img.resize(
        (
            target_width,
            target_height,
        ),
        Image.Resampling.LANCZOS,
    )

    if CONFIG["soften"]:
        img = img.filter(
            ImageFilter.GaussianBlur(
                CONFIG["soften_radius"]
            )
        )

    img = apply_darkening(
        img,
        CONFIG["cover_darkening"],
        CONFIG["cover_darkening_strength"],
    )

    return img


def get_cover_files():
    """
    Find all supported image files.
    """

    if not COVERS_DIR.exists():
        raise FileNotFoundError(
            "Covers directory not found:\n"
            f"{COVERS_DIR}"
        )

    extensions = {
        ".jpg",
        ".jpeg",
        ".png",
        ".webp",
    }

    files = sorted(
        (
            path
            for path in COVERS_DIR.iterdir()
            if path.is_file() and path.suffix.lower() in extensions
        ),
        key=lambda path: path.name.casefold(),
    )

    if not files:
        raise RuntimeError(
            "No cover images found in:\n"
            f"{COVERS_DIR}"
        )

    return files


def prepare_all_covers(files, rng):
    """
    Prepare all covers once.

    The same prepared images can then be reused if repeat_covers is enabled.
    """

    prepared = []

    large_count = 0

    for path in files:

        try:

            scale = choose_scale(
                rng,
                large_count,
            )

            if scale > 1.15:
                large_count += 1

            img = prepare_cover(
                path,
                scale,
            )

            prepared.append(
                {
                    "image": img,
                    "name": path.name,
                }
            )

        except Exception as exc:

            print(
                f"Warning: failed to process "
                f"{path.name}: {exc}"
            )

    return prepared


# ============================================================
# HORIZONTAL LAYOUT
# ============================================================

def make_horizontal_layout(
    canvas,
    covers,
    rng,
):
    """
    Build a normal horizontal-row collage.

    Covers are NOT rotated individually.

    The important difference from the previous version is that gap is measured directly between actual cover edges.
    """

    canvas_width, canvas_height = (
        canvas.size
    )

    gap = max(
        0,
        int(CONFIG["gap"]),
    )

    if not covers:
        return canvas

    x = gap
    y = gap

    row_height = 0
    cover_index = 0

    while y < canvas_height:

        if (
            cover_index >= len(covers)
            and not CONFIG["repeat_covers"]
        ):
            break

        # ----------------------------------------------------
        # Start a new sequence when necessary.
        # ----------------------------------------------------

        if cover_index >= len(covers):

            if not CONFIG["repeat_covers"]:
                break

            cover_index = 0

            if CONFIG["shuffle"]:
                rng.shuffle(covers)

        item = covers[cover_index]

        img = item["image"]

        w, h = img.size

        # ----------------------------------------------------
        # Does this cover fit in the current row?
        # ----------------------------------------------------

        if (
            x != gap
            and x + w > canvas_width - gap
        ):

            x = gap

            y += (
                row_height
                + gap
            )

            row_height = 0

            if y >= canvas_height:
                break

            # Now use this cover on the new row.

        # ----------------------------------------------------
        # If a single cover is wider than the canvas, place it anyway instead of looping forever.
        # ----------------------------------------------------

        if x == gap and w > canvas_width:
            paste_x = 0
        else:
            paste_x = int(x)

        # ----------------------------------------------------
        # Paste
        # ----------------------------------------------------

        canvas.paste(
            img,
            (
                paste_x,
                int(y),
            ),
        )

        x += w + gap

        row_height = max(
            row_height,
            h,
        )

        cover_index += 1

    return canvas


# ============================================================
# VERTICAL LAYOUT
# ============================================================

def make_vertical_layout(
    canvas,
    covers,
    rng,
):
    """
    Build a normal vertical-column collage.
    """

    canvas_width, canvas_height = (
        canvas.size
    )

    gap = max(
        0,
        int(CONFIG["gap"]),
    )

    if not covers:
        return canvas

    x = gap
    y = gap

    column_width = 0
    cover_index = 0

    while x < canvas_width:

        if (
            cover_index >= len(covers)
            and not CONFIG["repeat_covers"]
        ):
            break

        if cover_index >= len(covers):

            if not CONFIG["repeat_covers"]:
                break

            cover_index = 0

            if CONFIG["shuffle"]:
                rng.shuffle(covers)

        item = covers[cover_index]

        img = item["image"]

        w, h = img.size

        # ----------------------------------------------------
        # Start a new column.
        # ----------------------------------------------------

        if (
            y != gap
            and y + h > canvas_height - gap
        ):

            y = gap

            x += (
                column_width
                + gap
            )

            column_width = 0

            if x >= canvas_width:
                break

        # ----------------------------------------------------
        # Place cover.
        # ----------------------------------------------------

        if y == gap and h > canvas_height:
            paste_y = 0
        else:
            paste_y = int(y)

        canvas.paste(
            img,
            (
                int(x),
                paste_y,
            ),
        )

        y += h + gap

        column_width = max(
            column_width,
            w,
        )

        cover_index += 1

    return canvas


# ============================================================
# BUILD INTERMEDIATE COLLAGE
# ============================================================

def build_intermediate_collage(
    covers,
    rng,
):
    """
    Create the oversized unrotated collage.
    """

    intermediate_width, intermediate_height = (
        calculate_intermediate_size()
    )

    print(
        "Intermediate canvas: "
        f"{intermediate_width} x "
        f"{intermediate_height}"
    )

    canvas = Image.new(
        "RGB",
        (
            intermediate_width,
            intermediate_height,
        ),
        CONFIG["background"],
    )

    direction = CONFIG[
        "layout_direction"
    ]

    if direction == "horizontal":

        canvas = make_horizontal_layout(
            canvas,
            covers,
            rng,
        )

    elif direction == "vertical":

        canvas = make_vertical_layout(
            canvas,
            covers,
            rng,
        )

    else:

        raise ValueError(
            "layout_direction must be "
            "'horizontal' or 'vertical'"
        )

    return canvas


# ============================================================
# ROTATE WHOLE COLLAGE
# ============================================================

def rotate_whole_collage(img):
    """
    Rotate the entire intermediate collage.

    expand=True ensures that the rotated image is not
    clipped.
    """

    angle = get_rotation_angle()

    if abs(angle) < 0.0001:
        return img

    print(
        f"Rotating whole collage by "
        f"{angle:.2f} degrees..."
    )

    return img.rotate(
        angle,
        resample=Image.Resampling.BICUBIC,
        expand=True,
        fillcolor=CONFIG["background"],
    )


# ============================================================
# FINAL CROP
# ============================================================

def crop_to_output(img):
    """
    Crop the center of the rotated collage to the requested
    final output dimensions.
    """

    output_width = CONFIG["width"]
    output_height = CONFIG["height"]

    if (
        img.width < output_width
        or img.height < output_height
    ):
        raise RuntimeError(
            "Rotated collage is smaller than "
            "the requested output size. "
            f"Rotated: {img.size}, "
            f"required: "
            f"{output_width}x{output_height}"
        )

    left = (
        img.width - output_width
    ) // 2

    top = (
        img.height - output_height
    ) // 2

    right = (
        left + output_width
    )

    bottom = (
        top + output_height
    )

    return img.crop(
        (
            left,
            top,
            right,
            bottom,
        )
    )


# ============================================================
# MAIN
# ============================================================

def generate_wallpaper(covers_dir=None, output_path=None, options=None, progress_callback=None):
    """Build a wallpaper from local covers and save it to the requested path."""
    global COVERS_DIR, OUTPUT_PATH

    if covers_dir is not None:
        COVERS_DIR = Path(covers_dir).resolve()
    if output_path is not None:
        OUTPUT_PATH = Path(output_path).resolve()
    if options:
        CONFIG.update(options)

    if CONFIG["width"] < 1 or CONFIG["height"] < 1:
        raise ValueError("Output width and height must be positive.")

    def report(message):
        print(message)
        if progress_callback:
            progress_callback(message)

    print("=" * 64)
    print("Game Cover Wallpaper Generator")
    print("=" * 64)
    print(f"Final output:    {CONFIG['width']} x {CONFIG['height']}")
    print(f"Base layout:     {CONFIG['layout_direction']}")
    print(f"Whole rotation:  {get_rotation_angle():.2f}°")
    print(f"Gap:             {CONFIG['gap']} px")
    print(f"Cover height:    {CONFIG['cover_height']} px")
    print(f"Cover mode:      {CONFIG['cover_mode']}")
    print(f"Repeat covers:   {CONFIG['repeat_covers']}")
    print(f"Cover darkening: {CONFIG['cover_darkening']} ({CONFIG['cover_darkening_strength']})")
    print(f"Final darkening: {CONFIG['final_darkening']} ({CONFIG['final_darkening_strength']})")

    rng = random.Random(CONFIG["random_seed"])
    files = get_cover_files()
    report(f"Found {len(files)} cover files.")
    if CONFIG["shuffle"]:
        rng.shuffle(files)

    covers = prepare_all_covers(files, rng)
    if not covers:
        raise RuntimeError("No covers could be processed.")
    report(f"Processed {len(covers)} covers.")

    intermediate = build_intermediate_collage(covers, rng)
    rotated = rotate_whole_collage(intermediate)
    final_image = crop_to_output(rotated)
    final_image = apply_darkening(
        final_image,
        CONFIG["final_darkening"],
        CONFIG["final_darkening_strength"],
    )

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    final_image.save(OUTPUT_PATH)
    report(f"Saved wallpaper to {OUTPUT_PATH}")
    return OUTPUT_PATH


def main():
    """Parse command-line options and generate a wallpaper."""
    parser = argparse.ArgumentParser(description="Create a wallpaper from local game cover images.")
    parser.add_argument("--covers", type=Path, default=COVERS_DIR, help="Directory containing cover images.")
    parser.add_argument("--output", type=Path, default=OUTPUT_PATH, help="Path for the generated wallpaper.")
    parser.add_argument("--width", type=int, default=CONFIG["width"], help="Output width in pixels.")
    parser.add_argument("--height", type=int, default=CONFIG["height"], help="Output height in pixels.")
    parser.add_argument("--layout", choices=("horizontal", "vertical"), default=CONFIG["layout_direction"])
    parser.add_argument("--rotation", type=float, default=CONFIG["rotation_angle"], help="Rotation angle in degrees.")
    parser.add_argument("--cover-height", type=int, default=CONFIG["cover_height"], help="Cover height in pixels.")
    parser.add_argument("--gap", type=int, default=CONFIG["gap"], help="Space between covers in pixels.")
    parser.add_argument("--seed", type=int, default=CONFIG["random_seed"], help="Seed used for repeatable placement.")
    parser.add_argument("--cover-darkening", choices=("none", "uniform", "edge", "corners"), default=CONFIG["cover_darkening"])
    parser.add_argument("--cover-darkening-strength", type=float, default=CONFIG["cover_darkening_strength"])
    parser.add_argument("--final-darkening", choices=("none", "uniform", "edge", "corners"), default=CONFIG["final_darkening"])
    parser.add_argument("--final-darkening-strength", type=float, default=CONFIG["final_darkening_strength"])
    parser.add_argument("--corner-radius", type=float, default=CONFIG["corner_radius"])
    args = parser.parse_args()

    if args.width < 1 or args.height < 1 or args.cover_height < 1 or args.gap < 0:
        parser.error("width, height, and cover-height must be positive, and gap cannot be negative")
    if not 0 <= args.cover_darkening_strength <= 1 or not 0 <= args.final_darkening_strength <= 1:
        parser.error("darkening strengths must be between 0 and 1")
    if args.corner_radius <= 0:
        parser.error("corner-radius must be positive")

    options = {
        "width": args.width,
        "height": args.height,
        "layout_direction": args.layout,
        "rotation_angle": args.rotation,
        "cover_height": args.cover_height,
        "gap": args.gap,
        "random_seed": args.seed,
        "cover_darkening": args.cover_darkening,
        "cover_darkening_strength": args.cover_darkening_strength,
        "final_darkening": args.final_darkening,
        "final_darkening_strength": args.final_darkening_strength,
        "corner_radius": args.corner_radius,
    }
    generate_wallpaper(args.covers, args.output, options)


if __name__ == "__main__":
    main()