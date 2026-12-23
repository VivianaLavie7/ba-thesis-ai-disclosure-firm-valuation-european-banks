"""Tests of the text extraction: only the visible text of a PDF page is read."""
from pypdf import PdfReader, PdfWriter
from pypdf.generic import ArrayObject, DecodedStreamObject, DictionaryObject, FloatObject, NameObject

from aidi.text import count_words, pages_of

FONT = DictionaryObject({NameObject("/F1"): DictionaryObject({
    NameObject("/Type"): NameObject("/Font"), NameObject("/Subtype"): NameObject("/Type1"),
    NameObject("/BaseFont"): NameObject("/Helvetica")})})


def show(text, x, y):
    return f"BT /F1 10 Tf {x} {y} Td ({text}) Tj ET\n"


def write_pdf(path, pages, form="", form_matrix=(1, 0, 0, 1, 0, 0)):
    """One 600 x 800 page per content string; the form can be drawn with "/Fm Do"."""
    writer = PdfWriter()
    for content in pages:
        fm = DecodedStreamObject()
        fm.set_data(form.encode())
        fm.update({NameObject("/Type"): NameObject("/XObject"), NameObject("/Subtype"): NameObject("/Form"),
                   NameObject("/Matrix"): ArrayObject([FloatObject(v) for v in form_matrix]),
                   NameObject("/Resources"): DictionaryObject({NameObject("/Font"): FONT})})
        page = writer.add_blank_page(600, 800)
        page[NameObject("/Resources")] = DictionaryObject({
            NameObject("/Font"): FONT, NameObject("/XObject"): DictionaryObject({NameObject("/Fm"): writer._add_object(fm)})})
        stream = DecodedStreamObject()
        stream.set_data(content.encode())
        page[NameObject("/Contents")] = writer._add_object(stream)
    writer.write(str(path))
    return path


def test_double_page_is_read_once(tmp_path):
    left, right = "AI on the left", "AI on the right"
    path = write_pdf(tmp_path / "spread.pdf", [show(left, 50, 700) + show(right, 650, 700),
                                               show(left, -550, 700) + show(right, 50, 700)])
    assert count_words(PdfReader(str(path)).pages[0].extract_text()) == 8  # pypdf alone reads both pages
    assert [p.strip() for p in pages_of(path)] == [left, right]


def test_text_in_a_form_is_placed_on_the_page(tmp_path):
    form = show("inside", 900, 100) + show("outside", 1500, 100)  # scaled by 0.5 when drawn: x = 450 and 750
    text = pages_of(write_pdf(tmp_path / "a.pdf", ["q .5 0 0 .5 0 0 cm /Fm Do Q\n" + show("after", 50, 50)], form))[0]
    assert text.split() == ["inside", "after"]
    text = pages_of(write_pdf(tmp_path / "b.pdf", ["/Fm Do\n"], form, form_matrix=(.5, 0, 0, .5, 0, 0)))[0]
    assert text.split() == ["inside"]
