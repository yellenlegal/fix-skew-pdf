# fix_skew.py

A command-line tool to fix skewed (tilted) pages in PDF files. Useful for correcting scanned documents where pages were fed at an angle.

## Features

- Automatic skew detection using projection profile variance method
- Corrects skew up to ±5 degrees in 0.1° increments
- Preserves all other pages in the PDF unchanged
- High-quality output at 300 DPI (configurable)
- Works on any single page in a multi-page PDF

## Requirements

- Python 3.8+
- [pypdf](https://pypi.org/project/pypdf/)
- [NumPy](https://pypi.org/project/numpy/)
- [Pillow](https://pypi.org/project/Pillow/)
- [Poppler](https://poppler.freedesktop.org/) (for `pdftoppm`)

### Install dependencies

```bash
pip install pypdf numpy Pillow
```

**Poppler** (provides `pdftoppm`):
- macOS: `brew install poppler`
- Ubuntu/Debian: `sudo apt install poppler-utils`
- Windows: Download from [poppler releases](https://github.com/oschwartz10612/poppler-windows/releases)

## Usage

```bash
# Fix a skewed page in place
python3 fix_skew.py document.pdf 8

# Fix a page and save to a new file
python3 fix_skew.py scan.pdf 3 scan_fixed.pdf
```

### Arguments

| Argument | Description |
|----------|-------------|
| `input.pdf` | Path to the input PDF file |
| `page_number` | 1-indexed page number to deskew |
| `output.pdf` | *(optional)* Output path. Defaults to overwriting the input file |

### Example

```
$ python3 fix_skew.py "signed_contract.pdf" 8
Extracting page 8 at 300 DPI...
Detecting skew angle...
Detected skew: 1.3°
Rotating by 1.3°...
Reassembling PDF...
Done! Corrected 1.3° skew on page 8.
Saved to: signed_contract.pdf
```

## How it works

1. Extracts the target page as a high-resolution PNG using `pdftoppm`
2. Converts to grayscale and binarizes the image
3. Tests rotation angles from -5° to +5° in 0.1° steps
4. Scores each angle by the variance of horizontal projection profiles (straighter text = higher variance)
5. Rotates the original color image by the detected angle
6. Converts back to PDF and reassembles with the other pages

## License

MIT
