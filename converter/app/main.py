
from fastapi import FastAPI, Request, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pathlib import Path
import shutil
import logging
from .converters import convert_file_auto

logging.basicConfig(level=logging.INFO)

app = FastAPI(title="File to PDF Converter")
BASE_DIR = Path(__file__).resolve().parent

# Folders
UPLOADS_DIR = BASE_DIR / "uploads"
CONVERTED_DIR = BASE_DIR / "converted"
UPLOADS_DIR.mkdir(exist_ok=True)
CONVERTED_DIR.mkdir(exist_ok=True)

# Templates and static files
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")

# Homepage
@app.get("/")
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

# Convert route
@app.post("/convert")
async def convert(files: list[UploadFile] = File(...)):
    if not files:
        raise HTTPException(status_code=400, detail="No files uploaded")
    
    converted_files = []
    for file in files:
        try:
            tmp_path = UPLOADS_DIR / file.filename
            with open(tmp_path, "wb") as f:
                shutil.copyfileobj(file.file, f)

            converted_path = convert_file_auto(str(tmp_path))
            converted_files.append(converted_path)
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Conversion failed for {file.filename}: {e}")
    
    # Return first converted file (can be modified to return ZIP for multiple)
    return FileResponse(converted_files[0], media_type="application/pdf")
