"""Extract plain text from uploaded PDF and TXT resume files."""

from io import BytesIO
from pathlib import Path
from typing import Any


def extract_resume_text(uploaded_file: Any) -> str:
    """Return text from a named, file-like PDF or TXT upload.

    TXT files are decoded as UTF-8, with Latin-1 as a fallback for older
    files. PDF files are read with pypdf.
    """
    # Check the upload shape and extension before attempting to read it.
    filename = getattr(uploaded_file, "name", None)
    if not isinstance(filename, str) or not callable(
        getattr(uploaded_file, "read", None)
    ):
        raise ValueError("uploaded_file must have a filename and a read() method.")

    extension = Path(filename).suffix.lower()
    if extension not in {".pdf", ".txt"}:
        raise ValueError(
            "Unsupported file extension. Please upload a .pdf or .txt file."
        )

    # Read once so the same validated content is used by either parser.
    try:
        content = uploaded_file.read()
    except Exception as exc:
        raise ValueError("Unable to read the uploaded file.") from exc

    if not isinstance(content, (bytes, bytearray, str)):
        raise ValueError("The uploaded file must provide bytes or text when read.")
    if not content:
        raise ValueError("The uploaded file is empty.")

    if extension == ".txt":
        if isinstance(content, str):
            text = content
        else:
            try:
                text = bytes(content).decode("utf-8-sig")
            except UnicodeDecodeError:
                # Latin-1 maps every byte, allowing legacy text files to be read.
                text = bytes(content).decode("latin-1")
    else:
        if isinstance(content, str):
            raise ValueError("The PDF upload could not be read as binary data.")

        try:
            from pypdf import PdfReader
        except ImportError as exc:
            raise ImportError(
                "PDF support requires pypdf; install the project dependencies."
            ) from exc

        try:
            reader = PdfReader(BytesIO(bytes(content)))
            text = "\n".join(page.extract_text() or "" for page in reader.pages)
        except Exception as exc:
            raise ValueError("Unable to read or extract text from the PDF file.") from exc

    if not text.strip():
        raise ValueError("No readable text could be extracted from the uploaded file.")

    return text
