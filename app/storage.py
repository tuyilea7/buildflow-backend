"""
File storage — uses Cloudinary if configured, otherwise saves to local disk.
"""
import os
import shutil
import uuid
from pathlib import Path
from fastapi import UploadFile

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

CLOUDINARY_CLOUD_NAME = os.getenv("CLOUDINARY_CLOUD_NAME", "")
CLOUDINARY_API_KEY    = os.getenv("CLOUDINARY_API_KEY", "")
CLOUDINARY_API_SECRET = os.getenv("CLOUDINARY_API_SECRET", "")

USE_CLOUDINARY = all([CLOUDINARY_CLOUD_NAME, CLOUDINARY_API_KEY, CLOUDINARY_API_SECRET])

if USE_CLOUDINARY:
    import cloudinary
    import cloudinary.uploader
    cloudinary.config(
        cloud_name=CLOUDINARY_CLOUD_NAME,
        api_key=CLOUDINARY_API_KEY,
        api_secret=CLOUDINARY_API_SECRET,
    )


async def upload_file(file: UploadFile, folder: str = "buildflow") -> dict:
    """
    Upload a file and return { url, public_id, file_name, file_size, file_type }
    """
    contents = await file.read()
    file_size = len(contents)
    ext = file.filename.split(".")[-1].lower() if file.filename else "bin"
    original_name = file.filename or f"file.{ext}"

    if USE_CLOUDINARY:
        # Upload to Cloudinary
        result = cloudinary.uploader.upload(
            contents,
            folder=folder,
            resource_type="auto",
            public_id=f"{uuid.uuid4()}",
            use_filename=True,
            unique_filename=True,
        )
        return {
            "url":        result["secure_url"],
            "public_id":  result["public_id"],
            "file_name":  original_name,
            "file_size":  file_size,
            "file_type":  ext,
        }
    else:
        # Save locally
        unique_name = f"{uuid.uuid4()}_{original_name}"
        dest = UPLOAD_DIR / unique_name
        with open(dest, "wb") as f:
            f.write(contents)
        # Return a relative URL path
        return {
            "url":        f"/uploads/{unique_name}",
            "public_id":  unique_name,
            "file_name":  original_name,
            "file_size":  file_size,
            "file_type":  ext,
        }


def delete_file(public_id: str) -> None:
    if USE_CLOUDINARY:
        try:
            cloudinary.uploader.destroy(public_id, resource_type="auto")
        except Exception:
            pass
    else:
        path = UPLOAD_DIR / public_id
        if path.exists():
            path.unlink()
