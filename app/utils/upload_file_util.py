from supabase import create_client, Client
from io import BytesIO
from fastapi import HTTPException
from app.core.config import settings
import os

# Konfigurasi Supabase
SUPABASE_URL = settings.SUPABASE_URL
SUPABASE_KEY = settings.SUPABASE_KEY

if not SUPABASE_URL or not SUPABASE_KEY:
    raise ValueError("Supabase URL atau Key tidak ditemukan di file .env")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

SUPABASE_BUCKET = settings.SUPABASE_BUCKET_NAME

def upload_to_supabase(file_name: str, file_content: bytes) -> str:
    try:
        if ' ' in file_name:
            file_name = file_name.replace(' ', '-')
        response = supabase.storage.from_(SUPABASE_BUCKET).upload(file_name, file_content)
        if hasattr(response, 'status_code') and response.status_code >= 400:
            raise HTTPException(
                status_code=500,
                detail=f"Error uploading file to Supabase Storage: {getattr(response, 'data', None)}"
            )
        file_url = supabase.storage.from_(SUPABASE_BUCKET).get_public_url(file_name)
        if isinstance(file_url, dict):
            file_url = file_url.get("publicURL")
        if not file_url:
            raise HTTPException(
                status_code=500,
                detail="Failed to retrieve public URL for the uploaded file."
            )
        return file_url
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Supabase upload error: {str(e)}"
        )