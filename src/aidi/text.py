"""Text extraction from annual reports (PDF and ESEF XHTML) and word counting."""
import html
import re

from pypdf import PdfReader

WORD = re.compile(r"[A-Za-zÀ-ÿ]+(?:[-'][A-Za-zÀ-ÿ]+)*")


MARGIN = 5  # points (about 2 mm) that text may start outside the page, e.g. headers placed at the edge


def times(m, n):
    """Product of two PDF transformation matrices [a, b, c, d, e, f]."""
    return [m[0] * n[0] + m[1] * n[2], m[0] * n[1] + m[1] * n[3], m[2] * n[0] + m[3] * n[2], m[2] * n[1] + m[3] * n[3],
            m[4] * n[0] + m[5] * n[2] + n[4], m[4] * n[1] + m[5] * n[3] + n[5]]


def visible_text(page):
    """Text of a PDF page that starts inside the visible page.

    Some reports store double pages: the text of the neighbouring page then lies outside the page, where readers do not
    see it, but pypdf extracts it on both pages. pypdf gives the position of text in embedded forms (e.g. figures)
    relative to the form, so the position of the form on the page is added."""
    box, parts = page.cropbox, []
    forms = [([1, 0, 0, 1, 0, 0], page.get("/Resources"))]  # position and resources of the page and the open forms
    entering = []  # form called by "Do" whose content has not started yet

    def before(op, args, cm, tm):
        if entering:
            forms.append(entering.pop())
        if op == b"Do" and args:
            position, resources = forms[-1]
            form = resources["/XObject"][args[0]].get_object()
            matrix = [float(v) for v in form.get("/Matrix", [1, 0, 0, 1, 0, 0])]
            entering.append((times(times(matrix, cm), position), form.get("/Resources", resources)))

    def after(op, args, cm, tm):
        if op == b"Do" and args:
            if entering:  # image or empty form
                entering.clear()
            else:
                forms.pop()

    def keep(part, cm, tm, font, size):
        x, y = times(times(tm, cm), forms[-1][0])[4:]
        inside = box.left - MARGIN <= x <= box.right + MARGIN and box.bottom - MARGIN <= y <= box.top + MARGIN
        if inside or not part.strip():
            parts.append(part)

    page.extract_text(visitor_operand_before=before, visitor_operand_after=after, visitor_text=keep)
    return "".join(parts)


def pages_of(path):
    """Return the raw text of each page (PDF: only the visible text). XHTML files have no real pages: they are split at
    page-break markers when there are more than five, otherwise returned as one block."""
    if path.suffix == ".pdf":
        return [visible_text(p) for p in PdfReader(str(path)).pages]
    t = path.read_text(encoding="utf-8", errors="ignore")
    t = re.sub(r"(?is)<ix:header>.*?</ix:header>|<ix:hidden>.*?</ix:hidden>|<script.*?</script>|<style.*?</style>", " ", t)
    t = re.sub(r'data:[^"\')]+', " ", t)
    t = re.sub(r"(?i)<br\s*/?>|</?(p|div|tr|td|th|li|h\d|table)\b[^>]*>", "\n", t)
    # inline tags (span, ix:*, a, b, i ...) are removed without a space so words are not split
    t = html.unescape(re.sub(r"<[^>]+>", "", t))
    parts = re.split(r"(?i)page-break", t)
    return parts if len(parts) > 5 else [t]


def clean(t):
    t = re.sub(r"(\w)-\n(\w)", r"\1\2", t)  # join words hyphenated at line ends
    return re.sub(r"\s+", " ", t)


def count_words(t):
    return len(WORD.findall(t))
