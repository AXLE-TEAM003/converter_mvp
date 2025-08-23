from fastapi import FastAPI, Request, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pathlib import Path
import shutil
import tempfile
from .converters import convert_file_auto  # adjust import if needed

app = FastAPI(title="File to PDF Converter")

# ------------------------------
# Paths setup
# ------------------------------
BASE_DIR = Path(__file__).resolve().parent  # directory of main.py

# Templates
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

# Static files (optional, if you have css/js)
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")

# ------------------------------
# Routes
# ------------------------------
@app.get("/")
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/convert")
async def convert(files: list[UploadFile] = File(...)):
    converted_files = []
    for file in files:
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            shutil.copyfileobj(file.file, tmp)
            converted_path = convert_file_auto(tmp.name)
            converted_files.append(converted_path)
    if not converted_files:
        raise HTTPException(status_code=400, detail="No files converted")
    # For simplicity, return the first converted file
    return FileResponse(converted_files[0], media_type="application/pdf")
