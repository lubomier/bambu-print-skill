#!/usr/bin/env python3
"""Measure the thinnest line and the narrowest gap of a logo at its printed size.

Input: a PNG with a transparent background, or dark artwork on a light background.
All colours count as one shape: export one image per colour to check them separately.

Method: a disc rolls inside the shape (lines) and outside it (gaps). A place that the
disc cannot reach is too thin. Small losses at corners are ignored, but the tip of a
sharp point is reported, because it does not print either.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image

MAX_PIXELS = 1200  # a larger mark is scaled down to this width or height
MIN_FEATURE_PIXELS = 6  # fewer pixels per feature give no useful measurement
SEARCH_FACTOR = 2  # measure up to this multiple of the limit


class InputError(Exception):
    """The image cannot be measured."""


def load_shape(path: Path, invert: bool) -> np.ndarray:
    """Return the shape as a boolean array, cropped to its bounding box."""
    with Image.open(path) as image:
        rgba = image.convert("RGBA")
    alpha = rgba.getchannel("A")
    if alpha.getextrema()[0] < 128:
        level = alpha
    else:
        level = rgba.convert("L").point(lambda value: 255 - value)
    if invert:
        level = level.point(lambda value: 255 - value)
    box = level.point(lambda value: 255 if value >= 128 else 0).getbbox()
    if box is None:
        raise InputError("the image has no shape")
    level = level.crop(box)
    level.thumbnail((MAX_PIXELS, MAX_PIXELS), Image.Resampling.BOX)
    return np.asarray(level) >= 128


def distance_to(target: np.ndarray, limit: int) -> np.ndarray:
    """Return the distance of each pixel to the target, in pixels, capped at limit."""
    cap = limit * limit
    squared = np.where(target, 0, cap)
    for axis in (0, 1):
        best = squared.copy()
        for step in range(1, min(limit, squared.shape[axis])):
            ahead = [slice(None), slice(None)]
            behind = [slice(None), slice(None)]
            ahead[axis], behind[axis] = slice(step, None), slice(None, -step)
            ahead_key, behind_key = tuple(ahead), tuple(behind)
            np.minimum(best[behind_key], squared[ahead_key] + step * step, out=best[behind_key])
            np.minimum(best[ahead_key], squared[behind_key] + step * step, out=best[ahead_key])
        squared = best
    return np.sqrt(squared)


def too_thin(shape: np.ndarray, width: int) -> np.ndarray:
    """Return the pixels of the shape where a disc of this width does not fit."""
    radius = width / 2
    reach = int(radius * 3) + 3
    centres = shape & (distance_to(~shape, reach) >= radius)
    corner_loss = max(0.5 * radius, 2.0)
    return shape & (distance_to(centres, reach) >= radius + corner_loss)


def thinnest(shape: np.ndarray, cap: int) -> int:
    """Return the largest width, up to cap, that fits everywhere in the shape."""
    low, high = 0, cap
    while low < high:
        middle = (low + high + 1) // 2
        if too_thin(shape, middle).any():
            high = middle - 1
        else:
            low = middle
    return low


def measure(name: str, shape: np.ndarray, limit_mm: float, mm_per_pixel: float) -> bool:
    """Print the measured width and return True when it is not below the limit."""
    limit = round(limit_mm / mm_per_pixel)
    if limit < MIN_FEATURE_PIXELS:
        raise InputError(
            f"the resolution is too low: {limit_mm} mm is {limit} px, "
            f"and {MIN_FEATURE_PIXELS} px are necessary"
        )
    cap = limit * SEARCH_FACTOR
    found = thinnest(shape, cap)
    passed = found >= limit
    sign = ">=" if found == cap else "~"
    verdict = "OK" if passed else "TOO THIN"
    print(f"{name}: {sign} {found * mm_per_pixel:.2f} mm (limit {limit_mm} mm) {verdict}")
    return passed


def positive(text: str) -> float:
    value = float(text)
    if not 0 < value < 10_000:
        raise argparse.ArgumentTypeError("the value must be larger than 0")
    return value


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Measure the thinnest line and the narrowest gap of a logo at its printed size.",
        epilog="Exit codes: 0 = printable, 1 = a line or a gap is too thin, 2 = error.",
    )
    parser.add_argument("image", type=Path, help="a PNG file of the logo")
    parser.add_argument(
        "--width-mm", type=positive, required=True,
        help="the printed width of the mark, without the empty border of the image",
    )
    parser.add_argument("--min-line", type=positive, default=0.8, help="mm (default: 0.8)")
    parser.add_argument("--min-gap", type=positive, default=0.6, help="mm (default: 0.6)")
    parser.add_argument("--invert", action="store_true", help="the background is the shape")
    args = parser.parse_args(argv)

    try:
        shape = load_shape(args.image, args.invert)
        mm_per_pixel = args.width_mm / shape.shape[1]
        margin = round(args.min_gap / mm_per_pixel) * SEARCH_FACTOR * 2 + 4
        padded = np.pad(shape, margin)
        lines = measure("line", padded, args.min_line, mm_per_pixel)
        gaps = measure("gap", ~padded, args.min_gap, mm_per_pixel)
    except (InputError, OSError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    print(f"precision: about {mm_per_pixel:.2f} mm (one pixel)")
    return 0 if lines and gaps else 1


if __name__ == "__main__":
    sys.exit(main())
