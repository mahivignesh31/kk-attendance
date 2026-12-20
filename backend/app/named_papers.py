"""Print the open batch ID on the shared question paper.

Candidate Name, Roll Number, and Test Date stay blank.
Answer keys are not stamped.
"""

from __future__ import annotations

import io
from pathlib import Path

from pypdf import PdfReader, PdfWriter
from pypdf.generic import DecodedStreamObject, NameObject
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

NAMED_PAPER_FOLDERS = frozenset({"kk-ongole", "smse-darsi", "kk-guntur"})

# Page 1 header positions, shared by the Ongole, Darsi, and KK Guntur papers.
_RIGHT_X = 352.5
_BATCH_Y = 670.8
_FONT = 8.5


def _font_files() -> tuple[Path, Path]:
    pairs = (
        (
            Path("/System/Library/Fonts/Supplemental/Arial.ttf"),
            Path("/System/Library/Fonts/Supplemental/Arial Bold.ttf"),
        ),
        (
            Path("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"),
            Path("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"),
        ),
    )
    for regular, bold in pairs:
        if regular.is_file() and bold.is_file():
            return regular, bold
    raise FileNotFoundError("No Arial or Liberation Sans font is available to print the batch ID.")


def _register_fonts() -> None:
    if "Arial-Bold" in pdfmetrics.getRegisteredFontNames():
        return
    regular, bold = _font_files()
    pdfmetrics.registerFont(TTFont("Arial", str(regular)))
    pdfmetrics.registerFont(TTFont("Arial-Bold", str(bold)))


def batch_paper_path(folder: Path, batch_code: str, file_slug: str) -> Path:
    return folder / "named" / f"{batch_code}_{file_slug}_batch.pdf"


def ensure_batch_paper(source: Path, dest: Path, batch_code: str) -> Path:
    code = (batch_code or "").strip()
    if not code:
        raise ValueError("This batch has no batch ID to print.")
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.is_file() and dest.stat().st_mtime >= source.stat().st_mtime:
        return dest
    writer = PdfWriter()
    overlay = PdfReader(_stamp(code)).pages[0]
    for index, page in enumerate(PdfReader(str(source)).pages):
        copied = writer.add_page(page)
        if index == 0:
            _own_contents(writer, copied)
            copied.merge_page(overlay)
    with dest.open("wb") as handle:
        writer.write(handle)
    return dest


def _own_contents(writer: PdfWriter, page) -> None:
    contents = page.get_contents()
    if contents is None:
        return
    stream = DecodedStreamObject()
    stream.set_data(contents.get_data())
    page[NameObject("/Contents")] = writer._add_object(stream)


def _stamp(batch_code: str) -> io.BytesIO:
    _register_fonts()
    packet = io.BytesIO()
    page = canvas.Canvas(packet, pagesize=(595.2756, 841.8898))
    page.setFillColorRGB(1, 1, 1)
    # The printed Batch ID label includes a leading space.
    batch_label = pdfmetrics.stringWidth(" Batch ID: ", "Arial", _FONT)
    page.rect(_RIGHT_X + batch_label - 1, _BATCH_Y - 2, 120, 12, fill=1, stroke=0)
    page.setFillColorRGB(0, 0, 0)
    page.setFont("Arial-Bold", _FONT)
    page.drawString(_RIGHT_X + batch_label, _BATCH_Y, batch_code)
    page.save()
    packet.seek(0)
    return packet
