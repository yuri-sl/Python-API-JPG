from __future__ import annotations

from io import BytesIO
from zipfile import ZIP_DEFLATED, ZipFile

import fitz


class PdfConversionError(Exception):
    pass


def pdf_bytes_to_jpg_zip(pdf_bytes: bytes, zoom: float = 2.0, quality: int = 85) -> bytes:
    if not pdf_bytes:
        raise PdfConversionError("Arquivo vazio.")

    if zoom <= 0:
        raise PdfConversionError("zoom precisa ser > 0.")

    if quality < 1 or quality > 100:
        raise PdfConversionError("quality precisa estar entre 1 e 100.")

    try:
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    except Exception as e:
        raise PdfConversionError("PDF inválido ou corrompido.") from e

    if doc.page_count == 0:
        doc.close()
        raise PdfConversionError("PDF sem páginas.")

    mem = BytesIO()
    with ZipFile(mem, mode="w", compression=ZIP_DEFLATED) as zf:
        matrix = fitz.Matrix(zoom, zoom)
        for i in range(doc.page_count):
            page = doc.load_page(i)
            pix = page.get_pixmap(matrix=matrix, alpha=False)
            jpg_bytes = pix.tobytes(output="jpg", jpg_quality=quality)
            zf.writestr(f"page_{i+1:03d}.jpg", jpg_bytes)

    doc.close()
    return mem.getvalue()