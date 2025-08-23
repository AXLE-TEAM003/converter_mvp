from fastapi import FastAPI, Request, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pathlib import Path
import shutil
import tempfile
import logging
from .converters import convert_file_auto  # ensure this import works

# ------------------------------
# Logging
# ------------------------------
logging.basicConfig(level=logging.INFO)

# ------------------------------
# App setup
# ------------------------------
app = FastAPI(title="File to PDF Converter")

# Base directory (absolute paths)
BASE_DIR = Path(__file__).resolve().parent

# Ensure necessary folders exist
UPLOADS_DIR = BASE_DIR / "uploads"
CONVERTED_DIR = BASE_DIR / "converted"
UPLOADS_DIR.mkdir(exist_ok=True)
CONVERTED_DIR.mkdir(exist_ok=True)

# Templates and static files
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")

# ------------------------------
# Routes
# ------------------------------
@app.get("/")
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/convert")
async def convert(files: list[UploadFile] = File(...)):
    logging.info(f"Received {len(files)} files for conversion")
    if not files:
        raise HTTPException(status_code=400, detail="No files uploaded")

    converted_files = []
    for file in files:
        try:
            logging.info(f"Processing file: {file.filename}")
            tmp_path = UPLOADS_DIR / file.filename
            with open(tmp_path, "wb") as f:
                shutil.copyfileobj(file.file, f)
            
            # Convert the file
            converted_path = convert_file_auto(str(tmp_path))
            converted_files.append(converted_path)
            logging.info(f"File converted successfully: {converted_path}")

        except Exception as e:
            logging.error(f"Conversion failed for {file.filename}: {e}")
            raise HTTPException(status_code=500, detail=f"Conversion failed for {file.filename}: {e}")

    # Return the first converted file as example
    return FileResponse(converted_files[0], media_type="application/pdf")
