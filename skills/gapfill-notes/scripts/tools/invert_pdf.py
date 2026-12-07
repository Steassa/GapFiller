# -*- coding: utf-8 -*-
"""Make a dark (black-and-white inverted) copy of a PDF for reading at night.

  python tools/invert_pdf.py in.pdf out.pdf

Each page gets a white rectangle underneath its content and, on top, a white rectangle painted
with blend mode Difference, which turns every colour c into 1 - c. The text stays vector text,
so searching, copying, bookmarks and links keep working. Needs PyMuPDF (pip install pymupdf).
"""
import sys

BIG = b"-10000 -10000 30000 30000 re f"


def invert(src, dst):
    try:
        import pymupdf
    except ImportError:
        import fitz as pymupdf
    doc = pymupdf.open(str(src))
    gs = doc.get_new_xref()
    doc.update_object(gs, "<< /Type /ExtGState /BM /Difference /ca 1 /CA 1 >>")
    pre = doc.get_new_xref()
    doc.update_object(pre, "<<>>")
    doc.update_stream(pre, b"q 1 g " + BIG + b" Q\nq\n")
    post = doc.get_new_xref()
    doc.update_object(post, "<<>>")
    doc.update_stream(post, b"\nQ\nq /GFinv gs 1 g " + BIG + b" Q\n")
    done = set()
    for page in doc:
        px = page.xref
        # add ExtGState /GFinv to the page's resources
        t, v = doc.xref_get_key(px, "Resources")
        if t == "xref":
            rx, prefix = int(v.split()[0]), ""
        elif t == "dict":
            rx, prefix = px, "Resources/"
        else:
            raise RuntimeError("no Resources on page %d" % (page.number + 1))
        if (rx, prefix) not in done:
            et, ev = doc.xref_get_key(rx, prefix + "ExtGState")
            if et == "xref":
                doc.xref_set_key(int(ev.split()[0]), "GFinv", "%d 0 R" % gs)
            else:
                doc.xref_set_key(rx, prefix + "ExtGState/GFinv", "%d 0 R" % gs)
            done.add((rx, prefix))
        # contents become [underlay, original contents, inversion]
        ct, cv = doc.xref_get_key(px, "Contents")
        inner = cv if ct == "xref" else (cv.strip()[1:-1] if ct == "array" else "")
        doc.xref_set_key(px, "Contents", "[%d 0 R %s %d 0 R]" % (pre, inner, post))
    doc.save(str(dst), garbage=1, deflate=True)
    n = doc.page_count
    doc.close()
    return n


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    print("%d pages -> %s" % (invert(sys.argv[1], sys.argv[2]), sys.argv[2]))
