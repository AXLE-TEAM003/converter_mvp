from fastapi import FastAPI, UploadFile, File, HTTPException, Request
from fastapi.responses import FileResponse, HTMLResponse, StreamingResponse
from fastapi.templating import Jinja2Templates
from pathlib import Path
import shutil
import tempfile
import zipfile
import io
from typing import List

from .converters import convert_file_auto  # adjust if needed

app = FastAPI(title="File to PDF Converter")

# Templates folder
templates = Jinja2Templates(directory="app/templates")

@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/convert")
async def convert(files: List[UploadFile] = File(...)):
    if not files:
        raise HTTPException(status_code=400, detail="No files uploaded")

    temp_dir = tempfile.mkdtemp()
    pdf_paths = []

    try:
        for file in files:
            filename = Path(file.filename).name
            in_path = Path(temp_dir) / filename

            # Save each uploaded file
            with open(in_path, "wb") as f:
                content = await file.read()
                f.write(content)

            # Convert to PDF
            pdf_path = convert_file_auto(str(in_path))
            if not Path(pdf_path).exists():
                raise HTTPException(status_code=500, detail=f"Conversion failed for {filename}")

            pdf_paths.append(pdf_path)

        # If only one file → return PDF directly
        if len(pdf_paths) == 1:
            return FileResponse(
                pdf_paths[0],
                filename=f"{Path(pdf_paths[0]).stem}.pdf",
                media_type="application/pdf",
            )

        # If multiple files → return ZIP
        zip_buffer = io.BytesIO()
        with zipfile.ZipFile(zip_buffer, "w") as zipf:
            for pdf in pdf_paths:
                zipf.write(pdf, arcname=Path(pdf).name)

        zip_buffer.seek(0)
        return StreamingResponse(
            zip_buffer,
            media_type="application/zip",
            headers={"Content-Disposition": "attachment; filename=converted_pdfs.zip"},
        )

    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)
