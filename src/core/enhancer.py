"""
Image enhancement and upscaling module using Real-ESRGAN and GFPGAN
"""

import cv2
import numpy as np
from typing import Optional

try:
    import torch
    from basicsr.archs.rrdbnet_arch import RRDBNet
    from realesrgan import RealESRGANer
    from gfpgan import GFPGANer

    MODELS_AVAILABLE = True
except ImportError:
    MODELS_AVAILABLE = False


class Enhancer:
    """Enhance and upscale images using AI models."""

    def __init__(self):
        self.upsampler = None
        self.face_enhancer = None
        self.device = None
        self._load_models()

    def _load_models(self):
        """Load enhancement models."""
        if not MODELS_AVAILABLE:
            print("Warning: Enhancement models not available")
            return

        self.device = torch.device(
            "cuda" if torch.cuda.is_available() else "cpu"
        )

        # Load Real-ESRGAN
        try:
            model = RRDBNet(
                num_in_ch=3,
                num_out_ch=3,
                num_feat=64,
                num_block=23,
                num_grow_ch=32,
                scale=4
            )

            self.upsampler = RealESRGANer(
                scale=4,
                model_path="models/RealESRGAN_x4plus.pth",
                model=model,
                tile=400,
                tile_pad=10,
                pre_pad=0,
                half=self.device.type == "cuda"
            )
        except Exception as e:
            print(f"Could not load Real-ESRGAN: {e}")

        # Load GFPGAN
        try:
            self.face_enhancer = GFPGANer(
                model_path="models/GFPGANv1.4.pth",
                upscale=2,
                arch="clean",
                channel_multiplier=2,
                bg_upsampler=self.upsampler
            )
        except Exception as e:
            print(f"Could not load GFPGAN: {e}")

    def enhance(
            self,
            image: np.ndarray,
            scale: int = 4,
            face_enhance: bool = True
    ) -> np.ndarray:
        """
        Enhance and upscale image.

        Args:
            image: Input image (RGB)
            scale: Upscaling factor (2, 4, or 8)
            face_enhance: Whether to apply face enhancement

        Returns:
            Enhanced image (RGB)
        """
        # Convert RGB to BGR for OpenCV/models
        image_bgr = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

        # Apply face enhancement if requested and available
        if face_enhance and self.face_enhancer is not None:
            try:
                _, _, result = self.face_enhancer.enhance(
                    image_bgr,
                    has_aligned=False,
                    only_center_face=False,
                    paste_back=True
                )
                if result is not None:
                    image_bgr = result
            except Exception as e:
                print(f"Face enhancement failed: {e}")

        # Apply upscaling
        if self.upsampler is not None and scale > 1:
            try:
                result, _ = self.upsampler.enhance(
                    image_bgr,
                    outscale=scale
                )
                image_bgr = result
            except Exception as e:
                print(f"Upscaling failed: {e}")
                # Fallback to OpenCV resize
                image_bgr = self._fallback_upscale(image_bgr, scale)
        elif scale > 1:
            image_bgr = self._fallback_upscale(image_bgr, scale)

        # Convert back to RGB
        result = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)

        return result

    def _fallback_upscale(
            self,
            image: np.ndarray,
            scale: int
    ) -> np.ndarray:
        """Fallback upscaling using OpenCV."""
        h, w = image.shape[:2]
        new_h, new_w = h * scale, w * scale

        # Use INTER_LANCZOS4 for best quality
        result = cv2.resize(
            image,
            (new_w, new_h),
            interpolation=cv2.INTER_LANCZOS4
        )

        # Apply sharpening
        kernel = np.array([
            [-0.5, -1, -0.5],
            [-1, 7, -1],
            [-0.5, -1, -0.5]
        ])
        result = cv2.filter2D(result, -1, kernel)

        return np.clip(result, 0, 255).astype(np.uint8)

    def denoise(
            self,
            image: np.ndarray,
            strength: int = 10
    ) -> np.ndarray:
        """
        Remove noise from image.

        Args:
            image: Input image (RGB)
            strength: Denoising strength

        Returns:
            Denoised image
        """
        image_bgr = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

        result = cv2.fastNlMeansDenoisingColored(
            image_bgr,
            None,
            strength,
            strength,
            7,
            21
        )

        return cv2.cvtColor(result, cv2.COLOR_BGR2RGB)

    def adjust_contrast(
            self,
            image: np.ndarray,
            factor: float = 1.2
    ) -> np.ndarray:
        """Adjust image contrast."""
        lab = cv2.cvtColor(image, cv2.COLOR_RGB2LAB)
        l, a, b = cv2.split(lab)

        # Apply CLAHE to L channel
        clahe = cv2.createCLAHE(
            clipLimit=factor * 2,
            tileGridSize=(8, 8)
        )
        l = clahe.apply(l)

        lab = cv2.merge([l, a, b])
        return cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)