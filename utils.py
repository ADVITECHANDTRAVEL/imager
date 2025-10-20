# utils.py
from PIL import Image # type: ignore
from io import BytesIO

def open_image(file_bytes: bytes) -> Image.Image:
    """Open image from raw bytes using Pillow."""
    return Image.open(BytesIO(file_bytes))

def save_image_to_bytes(img, format='JPEG', quality=85):
    """
    Save PIL Image to bytes buffer.
    Default: JPEG with quality.
    Returns BytesIO positioned at 0.
    """
    buf = BytesIO()
    fmt = format.upper()
    if fmt == 'JPEG':
        # Convert to RGB to avoid issues with transparency
        img = img.convert('RGB')
        img.save(buf, format='JPEG', quality=int(quality), optimize=True)
    else:
        img.save(buf, format=fmt)
    buf.seek(0)
    return buf

def resize_image(img, width=None, height=None, scale=None):
    """Resize image preserving aspect ratio if only one dimension given."""
    w, h = img.size
    if scale:
        factor = float(scale)
        new_w = max(1, int(w * factor))
        new_h = max(1, int(h * factor))
    else:
        if width and height:
            new_w, new_h = int(width), int(height)
        elif width:
            new_w = int(width)
            new_h = max(1, int(h * (new_w / w)))
        elif height:
            new_h = int(height)
            new_w = max(1, int(w * (new_h / h)))
        else:
            return img
    return img.resize((new_w, new_h), Image.LANCZOS)

def crop_image(img, left, upper, right, lower):
    return img.crop((left, upper, right, lower))

def rotate_image(img, degrees):
    return img.rotate(float(degrees), expand=True)
