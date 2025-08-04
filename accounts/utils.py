import os
import uuid
from django.utils.text import slugify

def shorten_uploaded_filename(file):
    """Truncate the uploaded filename if it's too long (max 100 chars)."""
    name, ext = os.path.splitext(file.name)
    slug = slugify(name)[:80]  # max 80 chars for name part
    new_name = f"{slug}-{uuid.uuid4().hex[:8]}{ext}"
    if len(new_name) > 100:
        new_name = new_name[:100 - len(ext)] + ext
    file.name = new_name
    return file