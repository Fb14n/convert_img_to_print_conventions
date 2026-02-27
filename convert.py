"""
Konvertiert Bilder aus assets/ in druckfertige Formate (300 DPI) und speichert sie in output/.

Formate:
  3:2 / 2:3  -> 45,2 x 30,5 cm  (5339 x 3602 px)
  1:1        -> 30,5 x 30,5 cm  (3602 x 3602 px)
  Sonstige   -> Lange Seite 45,2 cm, kurze Seite mit weissem Rand auf 30,5 cm auffuellen
"""

import sys
import unicodedata
from pathlib import Path
from PIL import Image, ImageOps

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

Image.MAX_IMAGE_PIXELS = None  # Kein Limit für große Druckdateien

DPI = 300
LONG_PX = round(45.2 / 2.54 * DPI)   # 5339 px ≙ 45,2 cm
SHORT_PX = round(30.5 / 2.54 * DPI)  # 3602 px ≙ 30,5 cm

RATIO_TOLERANCE = 0.02  # ±2 % Toleranz für Formaterkennung


def detect_format(w: int, h: int) -> str:
    ratio = max(w, h) / min(w, h)
    if abs(ratio - 1.0) <= RATIO_TOLERANCE:
        return "1:1"
    if abs(ratio - 1.5) / 1.5 <= RATIO_TOLERANCE:
        return "3:2"
    return "special"


def pad_short_side(img: Image.Image, is_landscape: bool) -> Image.Image:
    """Skaliert die lange Seite auf LONG_PX und füllt nur die kurze Seite mit Weiß auf SHORT_PX auf."""
    if is_landscape:
        # Breite (lange Seite) → LONG_PX, Höhe skaliert proportional
        new_w = LONG_PX
        new_h = round(img.height * LONG_PX / img.width)
        resized = img.resize((new_w, new_h), Image.LANCZOS)
        canvas = Image.new("RGB", (LONG_PX, SHORT_PX), (255, 255, 255))
        pad_top = (SHORT_PX - new_h) // 2
        canvas.paste(resized, (0, pad_top))
    else:
        # Höhe (lange Seite) → LONG_PX, Breite skaliert proportional
        new_h = LONG_PX
        new_w = round(img.width * LONG_PX / img.height)
        resized = img.resize((new_w, new_h), Image.LANCZOS)
        canvas = Image.new("RGB", (SHORT_PX, LONG_PX), (255, 255, 255))
        pad_left = (SHORT_PX - new_w) // 2
        canvas.paste(resized, (pad_left, 0))
    return canvas


def convert_image(input_path: Path, output_path: Path) -> str:
    img = Image.open(input_path)
    img = ImageOps.exif_transpose(img)  # EXIF-Rotation korrigieren

    if img.mode not in ("RGB", "L"):
        img = img.convert("RGB")

    w, h = img.size
    fmt = detect_format(w, h)
    is_landscape = w >= h

    if fmt == "1:1":
        result = img.resize((SHORT_PX, SHORT_PX), Image.LANCZOS)

    elif fmt == "3:2":
        if is_landscape:
            result = img.resize((LONG_PX, SHORT_PX), Image.LANCZOS)
        else:
            result = img.resize((SHORT_PX, LONG_PX), Image.LANCZOS)

    else:  # Sonderformat: lange Seite auf 45,2 cm, kurze Seite mit weißem Rand auf 30,5 cm
        result = pad_short_side(img, is_landscape)

    result.save(output_path, dpi=(DPI, DPI), quality=95)
    return fmt


def main():
    base = Path(__file__).parent
    assets_dir = base / "assets"
    output_dir = base / "output"
    output_dir.mkdir(exist_ok=True)

    supported = {".jpg", ".jpeg", ".png"}
    images = sorted(f for f in assets_dir.iterdir() if f.suffix.lower() in supported)

    if not images:
        print("Keine Bilder in assets/ gefunden.")
        return

    counts: dict[str, int] = {"3:2": 0, "1:1": 0, "special": 0}

    for img_path in images:
        out_path = output_dir / (img_path.stem + ".jpg")
        fmt = convert_image(img_path, out_path)
        counts[fmt] += 1
        size_info = f"{LONG_PX}x{SHORT_PX}" if fmt in ("3:2", "special") else f"{SHORT_PX}x{SHORT_PX}"
        print(f"  {img_path.name:<40} [{fmt:>7}]  ->  {out_path.name}  ({size_info} px)")

    print(f"\n{'-' * 60}")
    print(f"  {'Total':<20} {len(images):>3} image(s)")
    print(f"  {'3:2 / 2:3':<20} {counts['3:2']:>3} image(s)  ->  {LONG_PX}x{SHORT_PX} px  (45.2 x 30.5 cm)")
    print(f"  {'1:1':<20} {counts['1:1']:>3} image(s)  ->  {SHORT_PX}x{SHORT_PX} px  (30.5 x 30.5 cm)")
    print(f"  {'Special':<20} {counts['special']:>3} image(s)  ->  {LONG_PX}x{SHORT_PX} px  (long side full, padded)")
    print(f"{'-' * 60}")
    print(f"  Output  ->  output/  @{DPI} DPI")


if __name__ == "__main__":
    main()
