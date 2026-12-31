import uuid
from pathlib import Path

from fastapi import UploadFile, HTTPException
from supabase import create_client

from app.core.config import (
    SUPABASE_URL,
    SUPABASE_KEY,
    SUPABASE_BUCKET
)

supabase = create_client(
    SUPABASE_URL,
    SUPABASE_KEY
)

ALLOWED_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png"
}

MAX_FILE_SIZE = 2 * 1024 * 1024

def validate_extension(filename: str):
    extension = Path(filename).suffix.lower()
    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Format gambar harus JPG, JPEG, atau PNG."
        )
    return extension

def generate_filename(extension):
    return f"{uuid.uuid4()}{extension}"

async def upload_image(file: UploadFile, bucket: str) -> str:
    extension = validate_extension(file.filename)
    data = await file.read(MAX_FILE_SIZE + 1)
    if len(data) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="Ukuran maksimal 2 MB.")

    if data.startswith(b"\xff\xd8\xff"):
        content_type = "image/jpeg"
    elif data.startswith(b"\x89PNG\r\n\x1a\n"):
        content_type = "image/png"
    else:
        raise HTTPException(status_code=400, detail="File bukan gambar JPG/PNG.")

    path = f"member/{generate_filename(extension)}"
    supabase.storage.from_(bucket).upload(path, data, {"content-type": content_type})
    return path

def delete_image(path: str, bucket: str) -> None:

    if not path:
        return

    (
        supabase
        .storage
        .from_(bucket)
        .remove([path])
    )

def get_signed_url(path: str, bucket: str, expires_in: int = 300) -> str:
    result = supabase.storage.from_(bucket).create_signed_url(path, expires_in)
    return result["signedURL"]