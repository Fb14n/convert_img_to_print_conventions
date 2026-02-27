# convert_img_to_print_convention

A Python script that batch-converts images from the `assets/` folder into **print-ready JPEGs** at 300 DPI, following fixed physical dimensions based on the image's aspect ratio.

---

## Output dimensions

| Detected format | Target size (cm) | Target size (px @ 300 DPI) |
|---|---|---|
| **3:2 or 2:3** | 45.2 × 30.5 cm | 5339 × 3602 px |
| **1:1** | 30.5 × 30.5 cm | 3602 × 3602 px |
| **Special** (anything else) | long side 45.2 cm, short side padded to 30.5 cm | 5339 × 3602 px |

For **special formats**, the long side always fills the full target width (no white border there). A uniform white border is added equally to **both ends of the short side** to reach the standard 30.5 cm. This handles wide formats like 16:9 panoramas or unconventional crop ratios.

Format detection uses a **±2 % tolerance**, so a slightly non-exact 3:2 crop is still treated as 3:2.

---

## Project structure

```
convert_jpg_to_print_convention/
├── assets/          ← Place your source images here (.jpg, .jpeg, .png)
├── output/          ← Converted images are written here (auto-created)
├── convert.py       ← The conversion script
└── README.md
```

---

## Requirements

- Python 3.10+
- [Pillow](https://pillow.readthedocs.io/)

Install dependencies inside the provided virtual environment:

```bash
.venv\Scripts\pip install pillow   # Windows
# or
.venv/bin/pip install pillow       # macOS / Linux
```

---

## Usage

1. Copy your source images (`.jpg`, `.jpeg`, or `.png`) into the `assets/` folder.
2. Run the script:

```bash
.venv\Scripts\python convert.py   # Windows
# or
.venv/bin/python convert.py       # macOS / Linux
```

3. Find the converted files in `output/`. All outputs are saved as **JPEG** with quality 95 and embedded 300 DPI metadata.

---

## Example output

```
  Anke_Gondel.jpg                          [    3:2]  →  Anke_Gondel.jpg          (5339×3602 px)
  Anke_Durchfahrt.jpg                      [    1:1]  →  Anke_Durchfahrt.jpg      (3602×3602 px)
  Christian - Saluteblick.jpg              [special]  →  Christian - Saluteblick.jpg  (5339×3602 px)

────────────────────────────────────────────────────────────
  Total                 93 image(s)
  3:2 / 2:3            80 image(s)  →  5339×3602 px  (45.2 × 30.5 cm)
  1:1                   4 image(s)  →  3602×3602 px  (30.5 × 30.5 cm)
  Special               9 image(s)  →  5339×3602 px  (long side full, padded)
────────────────────────────────────────────────────────────
  Output  →  output/  @300 DPI
```

---

## Notes

- **EXIF orientation** is automatically corrected before processing, so portrait shots taken on a phone will be handled correctly.
- Source images are **never modified**. All output goes exclusively to `output/`.
- The script handles arbitrarily large source files (no pixel-count limit).
- Re-running the script **overwrites** existing files in `output/` with the same name.
