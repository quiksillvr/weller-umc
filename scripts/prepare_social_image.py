#!/usr/bin/env python3
"""Prepare a 1200x630 JPEG for social previews from an approved photo."""
import argparse
from pathlib import Path
import os
import tempfile
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "public" / "images" / "approved" / "social-share.jpg"

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Church-approved JPEG, PNG or WebP photo")
    parser.add_argument("--fit", choices=("crop", "contain"), default="crop",
                        help="Center crop, or fit entire photo on cream background")
    args = parser.parse_args()
    with Image.open(args.source.expanduser()) as source:
        image = ImageOps.exif_transpose(source).convert("RGBA")
        background = Image.new("RGB", image.size, "#f8f5ec")
        background.paste(image, mask=image.getchannel("A"))
        if args.fit == "crop":
            result = ImageOps.fit(background, (1200, 630), Image.Resampling.LANCZOS)
        else:
            result = ImageOps.pad(background, (1200, 630), Image.Resampling.LANCZOS, color="#f8f5ec")
        # Fresh pixel canvas ensures no original metadata is retained.
        clean = Image.new("RGB", (1200, 630))
        clean.paste(result)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    tmp = None
    try:
        with tempfile.NamedTemporaryFile(dir=OUTPUT.parent, suffix=".jpg", delete=False) as handle:
            tmp = Path(handle.name)
        clean.save(tmp, "JPEG", quality=90, optimize=True)
        tmp.chmod(0o644)
        os.replace(tmp, OUTPUT)
    finally:
        if tmp:
            tmp.unlink(missing_ok=True)
    print(f"Social preview ready: {OUTPUT} (1200x630)")
if __name__ == "__main__":
    main()
