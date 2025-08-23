# converters.py
from pathlib import Path
from PIL import Image
import shutil
import subprocess
import os

BASE_DIR = Path(__file__).resolve().parent
CONVERTED_DIR = BASE_DIR / "converted"
CONVERTED_DIR.mkdir(exist_ok=True)

def convert_file_auto(file_path: str) -> str:
    """
    Convert a file to PDF.
    Supports:
        - Images (jpg/png)
        - PDFs (pass-through)
        - Word, Excel, PowerPoint using LibreOffice headless
    Returns path to converted PDF.
    """
    file_path = Path(file_path)
    ext = file_path.suffix.lower()
    output_path = CONVERTED_DIR / (file_path.stem + ".pdf")

    try:
        if ext in [".jpg", ".jpeg", ".png"]:
            # Convert image to PDF
            image = Image.open(file_path)
            image.convert("RGB").save(output_path)

        elif ext == ".pdf":
            # Already PDF, just copy
            shutil.copy(file_path, output_path)

        elif ext in [".docx", ".doc", ".xlsx", ".xls", ".pptx", ".ppt"]:
            # Use LibreOffice headless to convert to PDF
            # LibreOffice must be installed on Render
            cmd = [
                "libreoffice",
                "--headless",
                "--convert-to",
                "pdf",
                "--outdir",
                str(CONVERTED_DIR),
                str(file_path)
            ]
            result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            if result.returncode != 0:
                raise RuntimeError(f"LibreOffice conversion failed: {result.stderr.decode()}")

        else:
            raise ValueError(f"Unsupported file type: {ext}")

    except Exception as e:
        raise RuntimeError(f"Conversion failed for {file_path.name}: {e}")

    # Ensure the output file exists
    if not output_path.exists():
        # LibreOffice outputs PDF with same name in CONVERTED_DIR
        output_path = CONVERTED_DIR / (file_path.stem + ".pdf")
        if not output_path.exists():
            raise RuntimeError(f"Conversion output not found for {file_path.name}")

    return str(output_path)
