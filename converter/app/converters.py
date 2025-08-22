import subprocess
from pathlib import Path
import tempfile
import shutil

def convert_file_auto(input_path: str) -> str:
    """
    Convert any supported file (Word, Excel, PPT, Images, etc.) to PDF.
    Uses LibreOffice (soffice) in headless mode for documents,
    and Pillow fallback for images if needed.
    """
    input_path = Path(input_path)
    if not input_path.exists():
        raise FileNotFoundError(f"File not found: {input_path}")

    output_dir = input_path.parent
    pdf_path = output_dir / f"{input_path.stem}.pdf"

    # Try LibreOffice conversion
    try:
        subprocess.run(
            [
                "soffice",
                "--headless",
                "--convert-to", "pdf",
                "--outdir", str(output_dir),
                str(input_path),
            ],
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        return str(pdf_path)
    except subprocess.CalledProcessError as e:
        raise RuntimeError(f"LibreOffice conversion failed: {e.stderr.decode()}")
