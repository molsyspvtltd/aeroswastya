# app/steg/integrity.py
"""
Photo Integrity Verification Module.

When a steg photo is created, we compute its SHA-256 hash and store it in the database.
At every subsequent checkpoint, before extracting the hidden data, we re-compute the hash
and compare it to the stored value.

If the hash differs → the photo has been modified → reject it.

This catches:
- Any editing of the photo (cropping, filters, re-saving as JPEG, etc.)
- Deliberate tampering to hide health data
- Photo substitution attacks (traveler swaps their photo)
- File corruption

IMPORTANT: The steg photo MUST be saved as PNG.
JPEG compression is lossy and WILL destroy the LSB bits, making extraction impossible.
This module enforces PNG format and rejects any non-PNG input.
"""

import hashlib
import os
from pathlib import Path
from PIL import Image
from loguru import logger
from typing import Optional, Tuple


REQUIRED_FORMAT = "PNG"
PHOTO_STORAGE_DIR = "steg_photos"  # Relative to backend root. Use absolute path in production.


class PhotoIntegrity:
    """
    Handles SHA-256 hash computation and verification for steg photos.
    """

    @staticmethod
    def compute_hash(image_path: str) -> str:
        """
        Compute SHA-256 hash of a photo file.
        Reads raw file bytes — format-independent.

        Args:
            image_path: Path to the PNG photo file

        Returns:
            64-character lowercase hex SHA-256 hash string

        Raises:
            FileNotFoundError: If the file does not exist
            ValueError: If the file is not PNG format
        """
        path = Path(image_path)
        if not path.exists():
            raise FileNotFoundError(f"Photo not found: {image_path}")
        if not path.is_file():
            raise ValueError(f"Path is not a file: {image_path}")

        # Verify it's a PNG
        PhotoIntegrity._verify_png(image_path)

        # Compute hash in chunks to handle large files efficiently
        sha256 = hashlib.sha256()
        with open(image_path, "rb") as f:
            while chunk := f.read(65536):  # 64KB chunks
                sha256.update(chunk)

        file_hash = sha256.hexdigest()
        logger.debug(f"Hash computed: {path.name} → {file_hash[:16]}...")
        return file_hash

    @staticmethod
    def verify_hash(image_path: str, expected_hash: str) -> Tuple[bool, str]:
        """
        Verify a photo's SHA-256 hash against the stored expected value.

        Args:
            image_path: Path to the photo to verify
            expected_hash: The hash stored in the database when photo was created

        Returns:
            Tuple of (is_valid: bool, message: str)
            is_valid=True means photo has not been tampered with
        """
        try:
            actual_hash = PhotoIntegrity.compute_hash(image_path)

            if actual_hash == expected_hash:
                logger.debug(f"Hash verification PASSED: {Path(image_path).name}")
                return True, "Photo integrity verified. No tampering detected."
            else:
                logger.error(
                    f"Hash verification FAILED: {Path(image_path).name} | "
                    f"expected={expected_hash[:16]}... | actual={actual_hash[:16]}..."
                )
                return False, (
                    f"Photo hash mismatch. Expected: {expected_hash[:16]}... "
                    f"Got: {actual_hash[:16]}... Photo may have been tampered with."
                )

        except FileNotFoundError as e:
            return False, str(e)
        except Exception as e:
            logger.error(f"Hash verification error: {e}")
            return False, f"Hash verification failed with error: {e}"

    @staticmethod
    def ensure_png(image_path: str, output_path: Optional[str] = None) -> str:
        """
        Ensure a photo is saved as PNG format.
        If the input is JPEG or any other format, convert it to PNG.
        JPEG must be converted because JPEG compression destroys LSB data.

        Args:
            image_path: Path to input photo (any format)
            output_path: Optional output path. If None, replaces input with .png extension.

        Returns:
            Path to the PNG file (may be same as input if already PNG)
        """
        path = Path(image_path)

        # Check format
        with Image.open(image_path) as img:
            current_format = img.format

        if current_format == REQUIRED_FORMAT:
            logger.debug(f"Already PNG: {path.name}")
            return image_path

        # Convert to PNG
        if output_path is None:
            output_path = str(path.with_suffix(".png"))

        with Image.open(image_path) as img:
            # Convert to RGB if needed (removes alpha channel issues for JPEG input)
            if img.mode in ("RGBA", "LA", "P"):
                img = img.convert("RGB")
            img.save(output_path, format="PNG", optimize=False)

        logger.info(f"Converted {current_format} → PNG: {path.name} → {Path(output_path).name}")
        return output_path

    @staticmethod
    def get_photo_metadata(image_path: str) -> dict:
        """
        Get metadata about a photo: dimensions, format, file size, capacity.

        The LSB capacity tells us how many bytes can be hidden in this photo.
        Capacity = (width × height × 3) ÷ 8 bytes
        (3 channels RGB, 1 bit per channel, 8 bits per byte)

        Returns dict with photo metadata including max steg payload capacity.
        """
        path = Path(image_path)
        if not path.exists():
            raise FileNotFoundError(f"Photo not found: {image_path}")

        with Image.open(image_path) as img:
            width, height = img.size
            format_ = img.format
            mode = img.mode

        file_size_bytes = path.stat().st_size
        # LSB capacity: 1 bit per channel, 3 channels (RGB), 8 bits per byte
        lsb_capacity_bytes = (width * height * 3) // 8

        return {
            "path": str(path),
            "filename": path.name,
            "format": format_,
            "mode": mode,
            "width": width,
            "height": height,
            "pixels": width * height,
            "file_size_bytes": file_size_bytes,
            "file_size_kb": round(file_size_bytes / 1024, 1),
            "lsb_capacity_bytes": lsb_capacity_bytes,
            "lsb_capacity_kb": round(lsb_capacity_bytes / 1024, 1),
            "is_png": format_ == REQUIRED_FORMAT,
        }

    @staticmethod
    def _verify_png(image_path: str) -> None:
        """Internal: raise ValueError if file is not PNG."""
        with Image.open(image_path) as img:
            if img.format != REQUIRED_FORMAT:
                raise ValueError(
                    f"Photo must be PNG format. Got: {img.format}. "
                    f"Call ensure_png() first to convert JPEG to PNG."
                )

    @staticmethod
    def get_photo_storage_path(traveler_id: str, checkpoint_number: int) -> str:
        """
        Build the standardized storage path for a traveler's steg photo.
        Format: steg_photos/{traveler_id}/cp{checkpoint_number}.png

        Args:
            traveler_id: Unique traveler system ID
            checkpoint_number: 1, 2, or 3

        Returns:
            Full path string for the steg photo
        """
        safe_id = traveler_id.replace("/", "_").replace("\\", "_")
        dir_path = Path(PHOTO_STORAGE_DIR) / safe_id
        dir_path.mkdir(parents=True, exist_ok=True)
        return str(dir_path / f"cp{checkpoint_number}.png")
