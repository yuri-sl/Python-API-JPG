from __future__ import annotations

from fastapi import FastAPI, File, HTTPException, Query, UploadFile
from fastapi.responses import StreamingResponse

from .converter import PdfConversionError, pdf_bytes_to_jpg_zip


app = FastAPI(title="PDF -> JPG API", version="1.0.0")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/pdf-to-jpg")
async def pdf_to_jpg(
    file: UploadFile = File(...),
    zoom: float = Query(2.0, ge=0.1, le=10.0),
    quality: int = Query(85, ge=1, le=100),
):
    filename = file.filename or "arquivo.pdf"
    if not filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Envie um arquivo .pdf.")

    try:
        pdf_bytes = await file.read()
        zip_bytes = pdf_bytes_to_jpg_zip(pdf_bytes, zoom=zoom, quality=quality)
    except PdfConversionError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception:
        raise HTTPException(status_code=500, detail="Falha interna ao converter o PDF.")

    out_name = filename.rsplit(".", 1)[0] + "_jpgs.zip"
    return StreamingResponse(
        iter([zip_bytes]),
        media_type="application/zip",
        headers={"Content-Disposition": f'attachment; filename="{out_name}"'},
    )