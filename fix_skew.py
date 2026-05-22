#!/usr/bin/env python3
"""
Fix a skewed (tilted) page in a PDF file.

Usage:
    python3 fix_skew.py <input.pdf> <page_number> [output.pdf]

    page_number: 1-indexed page number to deskew
    output.pdf:  optional output path (defaults to overwriting input)

Examples:
    python3 fix_skew.py document.pdf 8
    python3 fix_skew.py scan.pdf 3 scan_fixed.pdf

Requires: pypdf, numpy, Pillow, pdftoppm (from poppler)
"""

import subprocess
import sys
import os
import tempfile
import numpy as np
from PIL import Image
from pypdf import PdfReader, PdfWriter


def detect_skew(img_path, angle_range=5.0, step=0.1):
    """Detect skew angle using projection profile variance method."""
    img = Image.open(img_path).convert("L")
    arr = np.array(img)

    # Binarize (invert so text is white)
    threshold = 180
    binary = (arr < threshold).astype(np.float64)

    best_angle = 0
    best_score = 0

    steps = int(angle_range * 2 / step) + 1
    for i in range(steps):
        angle = -angle_range + i * step
        rotated = Image.fromarray((binary * 255).astype(np.uint8)).rotate(
            angle, fillcolor=0
        )
        rot_arr = np.array(rotated)
        projection = rot_arr.sum(axis=1)
        score = np.var(projection)
        if score > best_score:
            best_score = score
            best_angle = angle

    return best_angle


def fix_skewed_page(src_pdf, page_num, dst_pdf=None, dpi=300):
    """
    Deskew a single page in a PDF.

    Args:
        src_pdf:   Path to input PDF
        page_num:  1-indexed page number to fix
        dst_pdf:   Path to output PDF (defaults to overwriting src_pdf)
        dpi:       Resolution for rasterization (default 300)
    """
    if dst_pdf is None:
        dst_pdf = src_pdf

    work_dir = tempfile.mkdtemp(prefix="deskew_")

    # Extract page as high-res image
    print(f"Extracting page {page_num} at {dpi} DPI...")
    subprocess.run(
        [
            "pdftoppm", "-f", str(page_num), "-l", str(page_num),
            "-r", str(dpi), "-png", src_pdf, os.path.join(work_dir, "page")
        ],
        check=True,
    )

    # Find the output image (pdftoppm naming varies)
    img_path = None
    for f in sorted(os.listdir(work_dir)):
        if f.startswith("page") and f.endswith(".png"):
            img_path = os.path.join(work_dir, f)
            break

    if img_path is None:
        raise FileNotFoundError("pdftoppm did not produce an image")

    # Detect skew
    print("Detecting skew angle...")
    angle = detect_skew(img_path)
    print(f"Detected skew: {angle:.1f}°")

    if abs(angle) < 0.1:
        print("Page is already straight (< 0.1°). No correction needed.")
        return

    # Deskew
    print(f"Rotating by {angle:.1f}°...")
    img_color = Image.open(img_path)
    deskewed = img_color.rotate(
        angle, resample=Image.BICUBIC, expand=False, fillcolor=(255, 255, 255)
    )

    # Convert to PDF
    if deskewed.mode == "RGBA":
        deskewed = deskewed.convert("RGB")
    deskewed_pdf = os.path.join(work_dir, "deskewed.pdf")
    deskewed.save(deskewed_pdf, "PDF", resolution=dpi)

    # Reassemble
    print("Reassembling PDF...")
    reader = PdfReader(src_pdf)
    deskew_reader = PdfReader(deskewed_pdf)
    writer = PdfWriter()

    for i in range(len(reader.pages)):
        if i == page_num - 1:
            writer.add_page(deskew_reader.pages[0])
        else:
            writer.add_page(reader.pages[i])

    with open(dst_pdf, "wb") as f:
        writer.write(f)

    # Cleanup
    for f in os.listdir(work_dir):
        os.remove(os.path.join(work_dir, f))
    os.rmdir(work_dir)

    print(f"Done! Corrected {angle:.1f}° skew on page {page_num}.")
    print(f"Saved to: {dst_pdf}")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)

    src = sys.argv[1]
    page = int(sys.argv[2])
    dst = sys.argv[3] if len(sys.argv) > 3 else None

    if not os.path.exists(src):
        print(f"Error: {src} not found")
        sys.exit(1)

    fix_skewed_page(src, page, dst)
