"""
File handling utilities for PhotoRevive
"""

import os
import json
import shutil
from pathlib import Path
from typing import List, Optional, Dict, Any
from datetime import datetime


class FileHandler:
    """Handle file operations for the application."""

    SUPPORTED_FORMATS = {
        '.jpg', '.jpeg', '.png', '.bmp',
        '.tiff', '.tif', '.webp'
    }

    def __init__(self, app_data_dir: Optional[str] = None):
        """
        Initialize file handler.

        Args:
            app_data_dir: Application data directory path
        """
        if app_data_dir:
            self.app_data_dir = Path(app_data_dir)
        else:
            # Default to user's app data
            self.app_data_dir = Path.home() / '.photorevive'

        self._ensure_directories()

    def _ensure_directories(self):
        """Create necessary directories."""
        directories = [
            self.app_data_dir,
            self.app_data_dir / 'cache',
            self.app_data_dir / 'temp',
            self.app_data_dir / 'history',
            self.app_data_dir / 'exports'
        ]

        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)

    @property
    def cache_dir(self) -> Path:
        """Get cache directory path."""
        return self.app_data_dir / 'cache'

    @property
    def temp_dir(self) -> Path:
        """Get temporary directory path."""
        return self.app_data_dir / 'temp'

    @property
    def history_dir(self) -> Path:
        """Get history directory path."""
        return self.app_data_dir / 'history'

    @property
    def exports_dir(self) -> Path:
        """Get exports directory path."""
        return self.app_data_dir / 'exports'

    def is_supported_format(self, file_path: str) -> bool:
        """
        Check if file format is supported.

        Args:
            file_path: Path to file

        Returns:
            True if format is supported
        """
        ext = Path(file_path).suffix.lower()
        return ext in self.SUPPORTED_FORMATS

    def get_supported_files(self, directory: str) -> List[Path]:
        """
        Get list of supported image files in directory.

        Args:
            directory: Directory path

        Returns:
            List of supported file paths
        """
        directory = Path(directory)
        if not directory.is_dir():
            return []

        files = []
        for file_path in directory.iterdir():
            if file_path.is_file() and self.is_supported_format(str(file_path)):
                files.append(file_path)

        return sorted(files)

    def generate_output_path(
            self,
            input_path: str,
            suffix: str = '_restored',
            output_dir: Optional[str] = None,
            format: Optional[str] = None
    ) -> Path:
        """
        Generate output file path.

        Args:
            input_path: Input file path
            suffix: Suffix to add to filename
            output_dir: Output directory (default: same as input)
            format: Output format (default: same as input)

        Returns:
            Generated output path
        """
        input_path = Path(input_path)

        # Determine output directory
        if output_dir:
            out_dir = Path(output_dir)
        else:
            out_dir = input_path.parent

        # Generate filename
        stem = input_path.stem
        ext = format if format else input_path.suffix
        if not ext.startswith('.'):
            ext = '.' + ext

        filename = f"{stem}{suffix}{ext}"
        output_path = out_dir / filename

        # Handle existing files
        counter = 1
        while output_path.exists():
            filename = f"{stem}{suffix}_{counter}{ext}"
            output_path = out_dir / filename
            counter += 1

        return output_path

    def save_to_history(
            self,
            image_path: str,
            metadata: Dict[str, Any]
    ) -> Path:
        """
        Save image processing to history.

        Args:
            image_path: Path to processed image
            metadata: Processing metadata

        Returns:
            Path to history entry
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        entry_dir = self.history_dir / timestamp
        entry_dir.mkdir(exist_ok=True)

        # Copy image
        image_path = Path(image_path)
        dest_image = entry_dir / image_path.name
        shutil.copy2(image_path, dest_image)

        # Save metadata
        metadata['timestamp'] = timestamp
        metadata['original_path'] = str(image_path)

        meta_path = entry_dir / 'metadata.json'
        with open(meta_path, 'w') as f:
            json.dump(metadata, f, indent=2)

        return entry_dir

    def get_history(self, limit: int = 50) -> List[Dict[str, Any]]:
        """
        Get processing history.

        Args:
            limit: Maximum number of entries to return

        Returns:
            List of history entries
        """
        entries = []

        for entry_dir in sorted(self.history_dir.iterdir(), reverse=True):
            if not entry_dir.is_dir():
                continue

            meta_path = entry_dir / 'metadata.json'
            if meta_path.exists():
                with open(meta_path) as f:
                    metadata = json.load(f)
                    metadata['path'] = str(entry_dir)
                    entries.append(metadata)

            if len(entries) >= limit:
                break

        return entries

    def clear_history(self, older_than_days: Optional[int] = None):
        """
        Clear processing history.

        Args:
            older_than_days: Only clear entries older than this many days
        """
        if older_than_days is None:
            # Clear all
            shutil.rmtree(self.history_dir)
            self.history_dir.mkdir()
        else:
            cutoff = datetime.now().timestamp() - (older_than_days * 86400)

            for entry_dir in self.history_dir.iterdir():
                if entry_dir.is_dir():
                    if entry_dir.stat().st_mtime < cutoff:
                        shutil.rmtree(entry_dir)

    def clear_cache(self):
        """Clear application cache."""
        shutil.rmtree(self.cache_dir)
        self.cache_dir.mkdir()

    def clear_temp(self):
        """Clear temporary files."""
        shutil.rmtree(self.temp_dir)
        self.temp_dir.mkdir()

    def get_disk_usage(self) -> Dict[str, int]:
        """
        Get disk usage for app directories.

        Returns:
            Dictionary with directory sizes in bytes
        """

        def get_size(path: Path) -> int:
            total = 0
            for entry in path.rglob('*'):
                if entry.is_file():
                    total += entry.stat().st_size
            return total

        return {
            'cache': get_size(self.cache_dir),
            'temp': get_size(self.temp_dir),
            'history': get_size(self.history_dir),
            'exports': get_size(self.exports_dir),
            'total': get_size(self.app_data_dir)
        }

    def save_settings(self, settings: Dict[str, Any]):
        """Save application settings."""
        settings_path = self.app_data_dir / 'settings.json'
        with open(settings_path, 'w') as f:
            json.dump(settings, f, indent=2)

    def load_settings(self) -> Dict[str, Any]:
        """Load application settings."""
        settings_path = self.app_data_dir / 'settings.json'

        if settings_path.exists():
            with open(settings_path) as f:
                return json.load(f)

        # Default settings
        return {
            'theme': 'dark',
            'language': 'en',
            'auto_save': False,
            'output_format': 'png',
            'output_quality': 95,
            'default_scale': 4,
            'gpu_enabled': True,
            'history_limit': 50
        }