# pdftextedit

A small command-line tool to **search, replace, and insert text** in PDF files,
built on [PyMuPDF](https://pymupdf.readthedocs.io/).

## How it works (and its limits)

A PDF stores text as **glyphs placed at fixed coordinates**, not as flowing
paragraphs. So "editing text" here means:

1. **find** the rectangle a match occupies (`page.search_for`),
2. **redact** it (cover it with a white box),
3. **draw** the new text in that spot.

This works well for **body text in a standard embedded font**. Be aware:

- Text does **not reflow** — later words don't shift if your replacement is a
  different length.
- **Unusual or subsetted fonts** may render slightly differently; tune with
  `--font` / `--fontsize`.
- Matches that span line breaks or use exotic encodings may not be found.

> ⚠️ Always keep your original — this writes to a **new** file by default.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

```bash
# See where text occurs (no changes made)
python pdftextedit.py find in.pdf "abc"

# Replace every "abc" with "bcd"
python pdftextedit.py replace in.pdf "abc" "bcd" -o out.pdf

# Find "abc" and append "efg" after it -> "abcefg"
python pdftextedit.py insert-after in.pdf "abc" "efg" -o out.pdf

# Limit to a single page, or tune the font
python pdftextedit.py replace in.pdf "abc" "bcd" --page 1 --fontsize 11 --font helv
```

If you omit `-o`, output defaults to `<input>.edited.pdf`.

## License

MIT for this wrapper. Note that **PyMuPDF is AGPL-3.0** — fine for personal use;
review its terms before redistributing commercially.
