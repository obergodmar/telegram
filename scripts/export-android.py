#!/usr/bin/env python3
"""Export flat editor RGBA colors as Telegram Android signed ARGB integers."""

import argparse
import re
from pathlib import Path


def export(source):
    lines = []
    seen = set()
    for line in source.splitlines():
        if not line.strip() or line.lstrip().startswith(("#", "//")):
            continue
        key, value = line.split(": ", 1)
        if key in seen:
            raise ValueError(f"Duplicate key: {key}")
        seen.add(key)
        if key in {"name", "shortname", "dark"}:
            continue
        if not re.fullmatch(r"#[0-9a-fA-F]{6}(?:[0-9a-fA-F]{2})?", value):
            raise ValueError(f"Invalid color for {key}: {value}")
        rgba = value[1:]
        argb = "ff" + rgba if len(rgba) == 6 else rgba[-2:] + rgba[:6]
        number = int(argb, 16)
        if number >= 2**31:
            number -= 2**32
        lines.append(f"{key}={number}")
    return "\n".join(lines) + "\n"


def export_file(source, wallpaper=None):
    colors = export(source)
    if wallpaper is None:
        return colors.encode("utf-8")
    # Solid/gradient wallpaper colors take precedence over the embedded image.
    colors = "".join(line + "\n" for line in colors.splitlines()
                     if not line.split("=", 1)[0].startswith("chat_wallpaper"))
    return colors.encode("utf-8") + b"WPS\n" + wallpaper + b"\nWPE\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wallpaper", type=Path, help="Embed a JPG or PNG chat background")
    args = parser.parse_args()
    wallpaper = None
    if args.wallpaper is not None:
        if args.wallpaper.suffix.lower() not in {".jpg", ".jpeg", ".png"}:
            parser.error("Wallpaper must be a JPG or PNG file")
        try:
            wallpaper = args.wallpaper.read_bytes()
        except OSError as error:
            parser.error(str(error))
    root = Path(__file__).resolve().parents[1]
    destination = root / "dist/android"
    destination.mkdir(parents=True, exist_ok=True)
    for source in sorted((root / "src").glob("*/android")):
        output = destination / f"catppuccin-{source.parent.name}.attheme"
        output.write_bytes(export_file(source.read_text(encoding="utf-8"), wallpaper))
        print(output.relative_to(root))
