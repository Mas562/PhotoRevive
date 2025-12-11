"""
AI-powered image colorization module
"""

import cv2
import numpy as np
from typing import Optional

try:
    import torch
    import torchvision.transforms as transforms

    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False


class Colorizer:
    """Colorize black and white images using AI."""

    def __init__(self):
        self.model = None
        self.device = None
        self._load_model()

    def _load_model(self):
        """Load the colorization model."""
        if not TORCH_AVAILABLE:
            print("Warning: PyTorch not available, using fallback colorization")
            return

        self.device = torch.device(
            "cuda" if torch.cuda.is_available() else "cpu"
        )

        # Load pre-trained colorization model
        # Using a simplified approach with OpenCV DNN
        # Can be replaced with DeOldify or similar
        try:
            prototxt = "models/colorization_deploy_v2.prototxt"
            caffemodel = "models/colorization_release_v2.caffemodel"
            pts_npy = "models/pts_in_hull.npy"

            self.model = cv2.dnn.readNetFromCaffe(prototxt, caffemodel)
            self.pts = np.load(pts_npy).transpose().reshape(2, 313, 1, 1)

            # Add cluster centers as 1x1 convolution
            class8 = self.model.getLayerId("class8_ab")
            conv8 = self.model.getLayerId("conv8_313_rh")
            self.model.getLayer(class8).blobs = [
                self.pts.astype(np.float32)
            ]
            self.model.getLayer(conv8).blobs = [
                np.full([1, 313], 2.606, dtype=np.float32)
            ]
        except Exception as e:
            print(f"Could not load colorization model: {e}")
            self.model = None

    def is_grayscale(self, image: np.ndarray) -> bool:
        """Check if image is grayscale."""
        if len(image.shape) == 2:
            return True
        if len(image.shape) == 3:
            # Check if all channels are equal
            return np.allclose(image[:, :, 0], image[:, :, 1]) and \
                np.allclose(image[:, :, 1], image[:, :, 2])
        return False

    def colorize(
            self,
            image: np.ndarray,
            strength: float = 1.0
    ) -> np.ndarray:
        """
        Colorize a grayscale image.

        Args:
            image: Input image (RGB or grayscale)
            strength: Colorization strength (0-1)

        Returns:
            Colorized image (RGB)
        """
        # Convert to grayscale if needed
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        else:
            gray = image.copy()

        # If model not available, return simple tinted version
        if self.model is None:
            return self._fallback_colorize(gray, strength)

        # Prepare image for model
        scaled = gray.astype(np.float32) / 255.0
        lab = cv2.cvtColor(
            cv2.cvtColor(
                (scaled * 255).astype(np.uint8),
                cv2.COLOR_GRAY2RGB
            ),
            cv2.COLOR_RGB2LAB
        )

        # Resize for model
        resized = cv2.resize(scaled, (224, 224))
        L = resized - 0.5

        # Run model
        self.model.setInput(cv2.dnn.blobFromImage(L))
        ab = self.model.forward()[0, :, :, :].transpose((1, 2, 0))

        # Resize ab channels back
        ab = cv2.resize(ab, (image.shape[1], image.shape[0]))

        # Apply strength
        ab = ab * strength

        # Combine L and ab channels
        L = lab[:, :, 0:1]
        colorized_lab = np.concatenate([L, ab * 128 + 128], axis=2)
        colorized = cv2.cvtColor(
            colorized_lab.astype(np.uint8),
            cv2.COLOR_LAB2RGB
        )

        return colorized

    def _fallback_colorize(
            self,
            gray: np.ndarray,
            strength: float
    ) -> np.ndarray:
        """Fallback colorization using sepia tone."""
        # Convert to 3 channels
        rgb = cv2.cvtColor(gray, cv2.COLOR_GRAY2RGB)

        # Apply sepia filter
        sepia_filter = np.array([
            [0.393, 0.769, 0.189],
            [0.349, 0.686, 0.168],
            [0.272, 0.534, 0.131]
        ])

        sepia = cv2.transform(rgb, sepia_filter)
        sepia = np.clip(sepia, 0, 255).astype(np.uint8)

        # Blend with original based on strength
        result = cv2.addWeighted(
            rgb, 1 - strength,
            sepia, strength,
            0
        )

        return result