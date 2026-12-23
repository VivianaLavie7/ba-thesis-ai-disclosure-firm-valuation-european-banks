"""Text extraction from annual reports (PDF and ESEF XHTML) and word counting."""
import html
import re

from pypdf import PdfReader

WORD = re.compile(r"[A-Za-zÀ-ÿ]+(?:[-'][A-Za-zÀ-ÿ]+)*")


def pages_of(path):
    """Return the raw text of each page. XHTML files have no real pages: they are split at
    page-break markers when there are more than five, otherwise returned as one block."""
    if path.suffix == ".pdf":
        return [(p.extract_text() or "") for p in PdfReader(str(path)).pages]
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
