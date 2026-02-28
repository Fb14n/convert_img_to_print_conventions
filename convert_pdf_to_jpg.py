"""
Konvertiert PDF-Dateien aus assets/ in druckfertige JPGs (300 DPI) und speichert sie in output/.

Zielformat: 210 x 305 mm  (2480 x 3602 px @ 300 DPI)
Das PDF wird proportional skaliert, sodass es in den Canvas passt.
Übrige Fläche wird mit Weiß aufgefüllt – keine Streckung, keine Beschneidung.
Mehrseitige PDFs erzeugen je Seite eine Datei: name_p1.jpg, name_p2.jpg, ...
"""

import sys
from pathlib import Path

import fitz  # PyMuPDF
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

DPI = 300
TARGET_W_MM = 210
TARGET_H_MM = 305
TARGET_W_PX = round(TARGET_W_MM / 25.4 * DPI)  # 2480 px
TARGET_H_PX = round(TARGET_H_MM / 25.4 * DPI)  # 3602 px


def render_pdf_page(page: fitz.Page) -> Image.Image:
    """Rendert eine PDF-Seite als PIL-Bild bei Ziel-DPI."""
    zoom = DPI / 72  # PDF-Standardauflösung ist 72 dpi
    mat = fitz.Matrix(zoom, zoom)
    pix = page.get_pixmap(matrix=mat, alpha=False)
    return Image.frombytes("RGB", (pix.width, pix.height), pix.samples)


def fit_onto_canvas(img: Image.Image) -> Image.Image:
    """Skaliert img proportional so, dass es in TARGET_W_PX x TARGET_H_PX passt,
    und bettet es zentriert auf einem weißen Canvas ein."""
    img_w, img_h = img.size
    scale = min(TARGET_W_PX / img_w, TARGET_H_PX / img_h)
    new_w = round(img_w * scale)
    new_h = round(img_h * scale)
    resized = img.resize((new_w, new_h), Image.LANCZOS)

    canvas = Image.new("RGB", (TARGET_W_PX, TARGET_H_PX), (255, 255, 255))
    offset_x = (TARGET_W_PX - new_w) // 2
    offset_y = (TARGET_H_PX - new_h) // 2
    canvas.paste(resized, (offset_x, offset_y))
    return canvas


def convert_pdf(pdf_path: Path, output_dir: Path) -> int:
    """Konvertiert alle Seiten einer PDF-Datei. Gibt Seitenanzahl zurück."""
    doc = fitz.open(str(pdf_path))
    num_pages = len(doc)

    for i, page in enumerate(doc):
        rendered = render_pdf_page(page)
        fitted = fit_onto_canvas(rendered)

        if num_pages == 1:
            out_name = pdf_path.stem + ".jpg"
        else:
            out_name = f"{pdf_path.stem}_p{i + 1}.jpg"

        out_path = output_dir / out_name
        fitted.save(out_path, dpi=(DPI, DPI), quality=95)
        print(f"  {pdf_path.name:<45} Seite {i + 1}/{num_pages}  ->  {out_name}")

    doc.close()
    return num_pages


def main():
    base = Path(__file__).parent
    assets_dir = base / "assets"
    output_dir = base / "output"
    output_dir.mkdir(exist_ok=True)

    pdfs = sorted(f for f in assets_dir.iterdir() if f.suffix.lower() == ".pdf")

    if not pdfs:
        print("Keine PDF-Dateien in assets/ gefunden.")
        return

    total_pages = 0
    for pdf_path in pdfs:
        total_pages += convert_pdf(pdf_path, output_dir)

    print(f"\n{'-' * 60}")
    print(f"  {len(pdfs)} PDF(s)  |  {total_pages} Seite(n) gesamt")
    print(f"  Zielgröße  :  {TARGET_W_PX} x {TARGET_H_PX} px  "
          f"({TARGET_W_MM} x {TARGET_H_MM} mm @ {DPI} DPI)")
    print(f"  Output     :  output/")
    print(f"{'-' * 60}")


if __name__ == "__main__":
    main()
