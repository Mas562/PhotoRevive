"""
Image loading, saving, and conversion utilities
"""

import cv2
import numpy as np
from PIL import Image
from pathlib import Path
from typing import Union, Tuple, Optional


def load_image(path: Union[str, Path]) -> np.ndarray:
    """
    Load image from file path.

    Args:
        path: Path to image file

    Returns:
        Image as RGB numpy array

    Raises:
        FileNotFoundError: If file doesn't exist
        ValueError: If file is not a valid image
    """
    path = Path(path)

    if not path.exists():
        raise FileNotFoundError(f"Image not found: {path}")

    # Try loading with PIL first (better format support)
    try:
        pil_image = Image.open(path)

        # Convert to RGB if necessary
        if pil_image.mode in ('RGBA', 'LA', 'P'):
            # Handle transparency
            background = Image.new('RGB', pil_image.size, (255, 255, 255))
            if pil_image.mode == 'P':
                pil_image = pil_image.convert('RGBA')
            background.paste(pil_image, mask=pil_image.split()[-1])
            pil_image = background
        elif pil_image.mode != 'RGB':
            pil_image = pil_image.convert('RGB')

        return np.array(pil_image)

    except Exception as e:
        # Fallback to OpenCV
        image = cv2.imread(str(path), cv2.IMREAD_COLOR)
        if image is None:
            raise ValueError(f"Could not load image: {path}")
        return cv2.cvtColor(image, cv2.COLOR_BGR2RGB)


def save_image(
    image: np.ndarray,
    path: Union[str, Path],
    quality: int = 95
) -> None:
    """
    Save image to file.

    Args:
        image: Image as RGB numpy array
        path: Output file path
        quality: JPEG quality (1-100)
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    # Convert to PIL Image
    pil_image = Image.fromarray(image)

    # Determine format from extension
    ext = path.suffix.lower()

    if ext in ('.jpg', '.jpeg'):
        pil_image.save(path, 'JPEG', quality=quality)
    elif ext == '.png':
        pil_image.save(path, 'PNG', optimize=True)
    elif ext == '.webp':
        pil_image.save(path, 'WEBP', quality=quality)
    elif ext in ('.tif', '.tiff'):
        pil_image.save(path, 'TIFF')
    elif ext == '.bmp':
        pil_image.save(path, 'BMP')
    else:
        # Default to PNG
        pil_image.save(path, 'PNG')


def convert_format(
    image: np.ndarray,
    from_format: str,
    to_format: str
) -> np.ndarray:
    """
    Convert image between color formats.

    Args:
        image: Input image
        from_format: Source format ('RGB', 'BGR', 'GRAY', 'LAB', 'HSV')
        to_format: Target format

    Returns:
        Converted image
    """
    if from_format == to_format:
        return image.copy()

    conversion_map = {
        ('RGB', 'BGR'): cv2.COLOR_RGB2BGR,
        ('BGR', 'RGB'): cv2.COLOR_BGR2RGB,
        ('RGB', 'GRAY'): cv2.COLOR_RGB2GRAY,
        ('BGR', 'GRAY'): cv2.COLOR_BGR2GRAY,
        ('GRAY', 'RGB'): cv2.COLOR_GRAY2RGB,
        ('GRAY', 'BGR'): cv2.COLOR_GRAY2BGR,
        ('RGB', 'LAB'): cv2.COLOR_RGB2LAB,
        ('LAB', 'RGB'): cv2.COLOR_LAB2RGB,
        ('RGB', 'HSV'): cv2.COLOR_RGB2HSV,
        ('HSV', 'RGB'): cv2.COLOR_HSV2RGB,
        ('BGR', 'LAB'): cv2.COLOR_BGR2LAB,
        ('LAB', 'BGR'): cv2.COLOR_LAB2BGR,
    }

    key = (from_format.upper(), to_format.upper())
    if key not in conversion_map:
        raise ValueError(f"Unsupported conversion: {from_format} -> {to_format}")

    return cv2.cvtColor(image, conversion_map[key])


def resize_image(
    image: np.ndarray,
    size: Tuple[int, int],
    keep_aspect: bool = True
) -> np.ndarray:
    """
    Resize image to specified size.

    Args:
        image: Input image
        size: Target size (width, height)
        keep_aspect: Whether to maintain aspect ratio

    Returns:
        Resized image
    """
    h, w = image.shape[:2]
    target_w, target_h = size

    if keep_aspect:
        # Calculate scale factor
        scale = min(target_w / w, target_h / h)
        new_w = int(w * scale)
        new_h = int(h * scale)
    else:
        new_w, new_h = target_w, target_h

    return cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_LANCZOS4)


def crop_image(
    image: np.ndarray,
    x: int,
    y: int,
    width: int,
    height: int
) -> np.ndarray:
    """
    Crop image to specified region.

    Args:
        image: Input image
        x: Left coordinate
        y: Top coordinate
        width: Crop width
        height: Crop height

    Returns:
        Cropped image
    """
    h, w = image.shape[:2]

    # Clamp coordinates
    x = max(0, min(x, w - 1))
    y = max(0, min(y, h - 1))
    x2 = min(x + width, w)
    y2 = min(y + height, h)

    return image[y:y2, x:x2].copy()


def rotate_image(
    image: np.ndarray,
    angle: float,
    expand: bool = True
) -> np.ndarray:
    """
    Rotate image by specified angle.

    Args:
        image: Input image
        angle: Rotation angle in degrees (counter-clockwise)
        expand: Whether to expand canvas to fit rotated image

    Returns:
        Rotated image
    """
    h, w = image.shape[:2]
    center = (w // 2, h // 2)

    # Get rotation matrix
    matrix = cv2.getRotationMatrix2D(center, angle, 1.0)

    if expand:
        # Calculate new image size
        cos = np.abs(matrix[0, 0])
        sin = np.abs(matrix[0, 1])
        new_w = int(h * sin + w * cos)
        new_h = int(h * cos + w * sin)

        # Adjust translation
        matrix[0, 2] += (new_w - w) / 2
        matrix[1, 2] += (new_h - h) / 2
    else:
        new_w, new_h = w, h

    return cv2.warpAffine(image, matrix, (new_w, new_h))


def flip_image(
    image: np.ndarray,
    horizontal: bool = True
) -> np.ndarray:
    """
    Flip image horizontally or vertically.

    Args:
        image: Input image
        horizontal: True for horizontal flip, False for vertical

    Returns:
        Flipped image
    """
    if horizontal:
        return cv2.flip(image, 1)
    else:
        return cv2.flip(image, 0)


def adjust_brightness(
    image: np.ndarray,
    factor: float
) -> np.ndarray:
    """
    Adjust image brightness.

    Args:
        image: Input image
        factor: Brightness factor (1.0 = no change, >1 = brighter)

    Returns:
        Adjusted image
    """
    hsv = cv2.cvtColor(image, cv2.COLOR_RGB2HSV).astype(np.float32)
    hsv[:, :, 2] = np.clip(hsv[:, :, 2] * factor, 0, 255)
    return cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB)


def adjust_saturation(
    image: np.ndarray,
    factor: float
) -> np.ndarray:
    """
    Adjust image saturation.

    Args:
        image: Input image
        factor: Saturation factor (1.0 = no change, 0 = grayscale)

    Returns:
        Adjusted image
    """
    hsv = cv2.cvtColor(image, cv2.COLOR_RGB2HSV).astype(np.float32)
    hsv[:, :, 1] = np.clip(hsv[:, :, 1] * factor, 0, 255)
    return cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB)


def get_image_info(image: np.ndarray) -> dict:
    """
    Get image information.

    Args:
        image: Input image

    Returns:
        Dictionary with image properties
    """
    h, w = image.shape[:2]
    channels = image.shape[2] if len(image.shape) == 3 else 1

    return {
        'width': w,
        'height': h,
        'channels': channels,
        'dtype': str(image.dtype),
        'size_bytes': image.nbytes,
        'size_mb': round(image.nbytes / (1024 * 1024), 2),
        'aspect_ratio': round(w / h, 2),
        'is_grayscale': channels == 1
    }


def create_thumbnail(
    image: np.ndarray,
    max_size: int = 256
) -> np.ndarray:
    """
    Create thumbnail of image.

    Args:
        image: Input image
        max_size: Maximum dimension size

    Returns:
        Thumbnail image
    """
    h, w = image.shape[:2]
    scale = max_size / max(w, h)

    if scale < 1:
        new_w = int(w * scale)
        new_h = int(h * scale)
        return cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_AREA)

    return image.copy()