"""
Main photo restoration pipeline
"""

import numpy as np
from typing import Callable, Optional

from .scratch_remover import ScratchRemover
from .colorizer import Colorizer
from .enhancer import Enhancer


class PhotoRestorer:
    """Main class for photo restoration pipeline."""

    def __init__(self):
        self.scratch_remover = None
        self.colorizer = None
        self.enhancer = None
        self._models_loaded = False

    def load_models(self, progress_callback: Optional[Callable] = None):
        """Load all AI models."""
        if self._models_loaded:
            return

        if progress_callback:
            progress_callback(10, "Loading scratch removal model...")
        self.scratch_remover = ScratchRemover()

        if progress_callback:
            progress_callback(30, "Loading colorization model...")
        self.colorizer = Colorizer()

        if progress_callback:
            progress_callback(50, "Loading enhancement model...")
        self.enhancer = Enhancer()

        self._models_loaded = True

    def restore(
            self,
            image: np.ndarray,
            settings: dict,
            progress_callback: Optional[Callable] = None
    ) -> np.ndarray:
        """
        Restore an old photo using specified settings.

        Args:
            image: Input image as numpy array (RGB)
            settings: Dictionary with restoration settings
            progress_callback: Optional callback for progress updates

        Returns:
            Restored image as numpy array
        """
        # Load models if needed
        if not self._models_loaded:
            self.load_models(progress_callback)

        result = image.copy()
        current_progress = 50

        # Step 1: Scratch removal
        if settings.get('scratch_removal', True):
            if progress_callback:
                progress_callback(current_progress, "Removing scratches...")
            result = self.scratch_remover.remove_scratches(result)
            current_progress += 15

        # Step 2: Colorization
        if settings.get('colorization', False):
            if progress_callback:
                progress_callback(current_progress, "Colorizing image...")
            strength = settings.get('colorization_strength', 0.8)
            result = self.colorizer.colorize(result, strength)
            current_progress += 15

        # Step 3: Enhancement (upscaling + face restoration)
        if settings.get('enhancement', True):
            if progress_callback:
                progress_callback(current_progress, "Enhancing image...")
            scale = settings.get('enhancement_scale', 4)
            face_enhance = settings.get('face_restoration', True)
            result = self.enhancer.enhance(result, scale, face_enhance)
            current_progress += 15

        if progress_callback:
            progress_callback(100, "Complete!")

        return result

    def quick_restore(self, image: np.ndarray) -> np.ndarray:
        """Quick restore with default settings."""
        return self.restore(image, {
            'scratch_removal': True,
            'colorization': False,
            'enhancement': True,
            'enhancement_scale': 2,
            'face_restoration': True
        })