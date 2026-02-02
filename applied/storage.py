"""File compression and storage for resumes and cover letters."""

import gzip
import shutil
import uuid
from pathlib import Path
from typing import Optional

DATA_DIR = Path.home() / ".applied"
FILES_DIR = DATA_DIR / "files"


def _ensure_files_dir() -> None:
    """Ensure the files directory exists."""
    FILES_DIR.mkdir(parents=True, exist_ok=True)


def store_file(source_path: str) -> str:
    """
    Compress and store a file.

    Returns the stored filename (relative to files dir).
    """
    _ensure_files_dir()
    source = Path(source_path).expanduser().resolve()

    if not source.exists():
        raise FileNotFoundError(f"File not found: {source_path}")

    # Generate unique filename preserving original extension
    ext = source.suffix
    stored_name = f"{uuid.uuid4()}{ext}.gz"
    dest = FILES_DIR / stored_name

    # Compress and store
    with open(source, "rb") as f_in:
        with gzip.open(dest, "wb") as f_out:
            shutil.copyfileobj(f_in, f_out)

    return stored_name


def retrieve_file(stored_name: str, dest_path: Optional[str] = None) -> bytes:
    """
    Retrieve and decompress a stored file.

    If dest_path is provided, writes to that path and returns empty bytes.
    Otherwise returns the decompressed content.
    """
    source = FILES_DIR / stored_name

    if not source.exists():
        raise FileNotFoundError(f"Stored file not found: {stored_name}")

    with gzip.open(source, "rb") as f:
        content = f.read()

    if dest_path:
        dest = Path(dest_path).expanduser().resolve()
        dest.write_bytes(content)
        return b""

    return content


def delete_file(stored_name: str) -> bool:
    """Delete a stored file. Returns True if file existed."""
    path = FILES_DIR / stored_name
    if path.exists():
        path.unlink()
        return True
    return False


def get_file_path(stored_name: str) -> Path:
    """Get the full path to a stored file."""
    return FILES_DIR / stored_name
