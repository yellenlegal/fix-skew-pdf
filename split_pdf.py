#!/usr/bin/env python3
"""
Split a multi-document scanned PDF into individually named files.

Usage:
    python3 split_pdf.py <input.pdf> <spec> [<spec> ...]

    Each <spec> is: pages:filename
    Pages can be a single number or a range (e.g., 1, 3-5, 7-7)

Examples:
    # Split page 1 and pages 2-3 into separate files
    python3 split_pdf.py scan.pdf "1:Cover Letter.pdf" "2-3:Invoice.pdf"

    # Split a 10-page scan into 3 documents
    python3 split_pdf.py docs.pdf "1-4:Bank Statement Jan.pdf" "5-6:Tax Notice.pdf" "7-10:Credit Card Statement.pdf"

    # Interactive mode: shows page count and prompts for specs
    python3 split_pdf.py scan.pdf

Requires: pypdf
"""

import sys
import os
from pypdf import PdfReader, PdfWriter


def split_pdf(src, specs):
    """
    Split a PDF into multiple files.

    Args:
        src: Path to source PDF
        specs: List of (start_page, end_page, output_filename) tuples (1-indexed, inclusive)
    """
    reader = PdfReader(src)
    total = len(reader.pages)
    src_dir = os.path.dirname(os.path.abspath(src))

    print(f"Source: {os.path.basename(src)} ({total} pages)")
    print()

    for start, end, name in specs:
        if start < 1 or end > total or start > end:
            print(f"  ERROR: pages {start}-{end} out of range (1-{total}), skipping: {name}")
            continue

        writer = PdfWriter()
        for p in range(start - 1, end):
            writer.add_page(reader.pages[p])

        out_path = os.path.join(src_dir, name)
        with open(out_path, "wb") as f:
            writer.write(f)

        page_desc = str(start) if start == end else f"{start}-{end}"
        print(f"  pp {page_desc:>5s} -> {name}")

    print(f"\nDone. {len(specs)} files created.")


def parse_spec(spec_str):
    """Parse a 'pages:filename' spec string."""
    if ":" not in spec_str:
        print(f"ERROR: Invalid spec '{spec_str}'. Expected format: pages:filename")
        sys.exit(1)

    pages_part, filename = spec_str.split(":", 1)
    filename = filename.strip()

    if "-" in pages_part:
        start, end = pages_part.split("-", 1)
        start, end = int(start.strip()), int(end.strip())
    else:
        start = end = int(pages_part.strip())

    return (start, end, filename)


def interactive_mode(src):
    """Prompt user for split specs interactively."""
    reader = PdfReader(src)
    total = len(reader.pages)
    print(f"Source: {os.path.basename(src)} ({total} pages)")
    print()
    print("Enter split specs, one per line (format: pages:filename)")
    print("Examples: '1:Cover Letter.pdf' or '2-5:Bank Statement.pdf'")
    print("Enter a blank line when done.")
    print()

    specs = []
    while True:
        try:
            line = input("  > ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not line:
            break
        specs.append(parse_spec(line))

    return specs


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    src = sys.argv[1]
    if not os.path.exists(src):
        print(f"Error: {src} not found")
        sys.exit(1)

    if len(sys.argv) < 3:
        # Interactive mode
        specs = interactive_mode(src)
    else:
        specs = [parse_spec(s) for s in sys.argv[2:]]

    if specs:
        split_pdf(src, specs)
    else:
        print("No specs provided. Nothing to do.")
