#!/usr/bin/env python3
"""pdftextedit — a small PDF text search/replace/insert tool built on PyMuPDF.

PDFs store text as glyphs placed at fixed coordinates, not as flowing
paragraphs, so "editing" here means: find the rectangle a piece of text
occupies, cover it (redact), and draw new text in its place. This works well
for body text in a standard embedded font; unusual or subsetted fonts may
look slightly off. Text does not reflow.
"""

import argparse
import sys

try:
    import fitz  # PyMuPDF
except ImportError:
    sys.exit(
        "PyMuPDF is not installed. Activate the venv or run:\n"
        "    pip install PyMuPDF"
    )


def _default_out(path, suffix):
    """Insert a suffix before the .pdf extension for a default output name."""
    if path.lower().endswith(".pdf"):
        return path[:-4] + suffix + ".pdf"
    return path + suffix + ".pdf"


def _iter_pages(doc, page_arg):
    """Yield the pages to operate on. page_arg is a 1-based page number or None."""
    if page_arg is None:
        yield from doc
    else:
        if page_arg < 1 or page_arg > doc.page_count:
            sys.exit(f"Page {page_arg} out of range (1-{doc.page_count}).")
        yield doc[page_arg - 1]


def cmd_find(args):
    """Report where a string occurs, without changing anything."""
    doc = fitz.open(args.input)
    total = 0
    for pno, page in enumerate(doc, start=1):
        if args.page and pno != args.page:
            continue
        rects = page.search_for(args.text)
        for r in rects:
            print(f"page {pno}: at ({r.x0:.0f}, {r.y0:.0f})  size {r.width:.0f}x{r.height:.0f}")
        total += len(rects)
    doc.close()
    print(f"\nFound {total} occurrence(s) of {args.text!r}.")


def _apply_edit(args, make_text):
    """Shared redact-and-reinsert loop.

    make_text(found) -> the string to draw in place of each match.
    """
    doc = fitz.open(args.input)
    color = (0, 0, 0)
    fill = (1, 1, 1)  # white box under the old text
    total = 0
    for pno, page in enumerate(doc, start=1):
        if args.page and pno != args.page:
            continue
        rects = page.search_for(args.search)
        for r in rects:
            page.add_redact_annot(
                r,
                text=make_text(args),
                fontname=args.font,
                fontsize=args.fontsize or r.height * 0.8,
                text_color=color,
                fill=fill,
                align=fitz.TEXT_ALIGN_LEFT,
            )
        if rects:
            page.apply_redactions()
        total += len(rects)

    if total == 0:
        doc.close()
        sys.exit(f"No occurrences of {args.search!r} found — nothing written.")

    out = args.output or _default_out(args.input, ".edited")
    doc.save(out, garbage=4, deflate=True)
    doc.close()
    print(f"Replaced {total} occurrence(s) of {args.search!r}.")
    print(f"Wrote {out}")


def cmd_replace(args):
    _apply_edit(args, lambda a: a.replacement)


def cmd_insert_after(args):
    # "add efg after abc" -> draw "abcefg" in the slot the match occupied.
    _apply_edit(args, lambda a: a.search + a.addition)


def build_parser():
    p = argparse.ArgumentParser(
        prog="pdftextedit",
        description="Search, replace, and insert text in PDF files.",
    )
    sub = p.add_subparsers(dest="command", required=True)

    def add_common_opts(sp):
        sp.add_argument("-o", "--output", help="output PDF path (default: <input>.edited.pdf)")
        sp.add_argument("--page", type=int, help="limit to a single 1-based page number")
        sp.add_argument("--font", default="helv", help="font for new text (default: helv)")
        sp.add_argument("--fontsize", type=float, help="font size (default: auto from match height)")

    # find
    f = sub.add_parser("find", help="report where a string occurs (no changes)")
    f.add_argument("input", help="input PDF path")
    f.add_argument("text", help="text to search for")
    f.add_argument("--page", type=int, help="limit to a single 1-based page number")
    f.set_defaults(func=cmd_find)

    # replace
    r = sub.add_parser("replace", help="replace SEARCH with REPLACEMENT")
    r.add_argument("input", help="input PDF path")
    r.add_argument("search", help="text to find")
    r.add_argument("replacement", help="text to substitute")
    add_common_opts(r)
    r.set_defaults(func=cmd_replace)

    # insert-after
    i = sub.add_parser("insert-after", help="find SEARCH and append ADDITION after it")
    i.add_argument("input", help="input PDF path")
    i.add_argument("search", help="text to find")
    i.add_argument("addition", help="text to add immediately after the match")
    add_common_opts(i)
    i.set_defaults(func=cmd_insert_after)

    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
