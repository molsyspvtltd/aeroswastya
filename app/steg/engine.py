# app/steg/engine.py
"""
LSB (Least Significant Bit) Steganography Engine.

THEORY:
Every pixel in a PNG image has 3 color channels: Red, Green, Blue.
Each channel is stored as an 8-bit integer (0-255).
The Least Significant Bit (LSB) of each channel contributes only 1/256 of the color value.

Changing the LSB:
  Red channel: 10110110 (182) → 10110111 (183)
  Color change: 182 → 183. Human eye cannot distinguish this difference.

We use 1 bit per channel × 3 channels per pixel = 3 bits per pixel.
A 3MP photo: 3,000,000 pixels × 3 bits = 9,000,000 bits = 1,125,000 bytes (~1.1 MB)
Our typical ICD-10 payload after encryption + base64: ~600-800 bytes
We use LESS THAN 0.1% of available capacity.

IMPLEMENTATION:
We use the `stegano` library which implements a clean, tested LSB algorithm.
The library handles the bit manipulation correctly.
We add a 4-byte little-endian length header before the payload so the extractor
knows exactly how many bits to read, and stops reading at the right point.

LENGTH HEADER FORMAT:
- 4 bytes, little-endian unsigned 32-bit integer
- Stores the number of characters in the payload string
- Embedded first, before the actual payload
- Total embedded data = 4 bytes (header) + N bytes (payload)

CAPACITY CHECK:
Before embedding, we verify the photo is large enough to hold the payload.
We raise an error if the photo is too small (shouldn't happen with any modern phone photo).
"""

import struct
from pathlib import Path
from PIL import Image
from stegano import lsb
from loguru import logger
from typing import Tuple, Optional


# Length header: 4 bytes, little-endian uint32
HEADER_FORMAT = "<I"       # < = little-endian, I = unsigned int (4 bytes)
HEADER_SIZE_BYTES = 4

# Minimum photo size to accept (very conservative — even 640x480 is fine)
MIN_PHOTO_WIDTH = 400
MIN_PHOTO_HEIGHT = 400


class LSBEngine:
    """
    Core LSB steganography engine.
    Wraps the stegano library with AeroHealth-specific conventions:
    - Length-prefixed payload
    - Capacity validation
    - PNG format enforcement
    - Comprehensive logging
    """

    @staticmethod
    def embed(
        image_path: str,
        payload: str,
        output_path: str,
    ) -> Tuple[str, int]:
        """
        Embed a text payload into a PNG image using LSB steganography.

        Process:
        1. Open and validate the image (must be PNG, must be large enough)
        2. Prepend 4-byte length header to payload
        3. Use stegano.lsb.hide() to embed into pixel LSBs
        4. Save result as PNG to output_path (lossless — preserves LSBs)
        5. Return output path and total bits written

        Args:
            image_path: Path to the input PNG photo (clean, no existing steg)
            payload: The Base64-encoded encrypted string to embed
            output_path: Path to save the steg output PNG

        Returns:
            Tuple of (output_path: str, bits_written: int)

        Raises:
            FileNotFoundError: Input image not found
            ValueError: Image not PNG, too small, or payload too large
            RuntimeError: stegano library error during embedding
        """
        # ── Validate input image ─────────────────────────────────────
        input_path = Path(image_path)
        if not input_path.exists():
            raise FileNotFoundError(f"Input image not found: {image_path}")

        with Image.open(image_path) as img:
            if img.format != "PNG":
                raise ValueError(
                    f"Input must be PNG format, got {img.format}. "
                    "Call PhotoIntegrity.ensure_png() before embedding."
                )
            width, height = img.size
            if width < MIN_PHOTO_WIDTH or height < MIN_PHOTO_HEIGHT:
                raise ValueError(
                    f"Photo too small: {width}x{height}. "
                    f"Minimum: {MIN_PHOTO_WIDTH}x{MIN_PHOTO_HEIGHT}"
                )

        # ── Check capacity ───────────────────────────────────────────
        lsb_capacity_bytes = (width * height * 3) // 8
        header_bytes = HEADER_SIZE_BYTES
        payload_bytes = len(payload.encode("utf-8"))
        total_bytes_needed = header_bytes + payload_bytes

        if total_bytes_needed > lsb_capacity_bytes:
            raise ValueError(
                f"Payload too large for this image. "
                f"Need {total_bytes_needed} bytes, "
                f"image capacity is {lsb_capacity_bytes} bytes. "
                f"Use a larger photo."
            )

        logger.debug(
            f"Capacity check: image={lsb_capacity_bytes} bytes | "
            f"payload={total_bytes_needed} bytes | "
            f"usage={100*total_bytes_needed/lsb_capacity_bytes:.2f}%"
        )

        # ── Build length-prefixed payload ────────────────────────────
        # Pack the payload length as 4-byte little-endian uint32
        # Convert to character representation for stegano (works with text)
        length_header = struct.pack(HEADER_FORMAT, payload_bytes)

        # Stegano's lsb.hide() expects a string message
        # We encode the binary header as Latin-1 (preserves all byte values 0-255)
        header_str = length_header.decode("latin-1")
        full_message = header_str + payload

        # ── Embed using stegano ──────────────────────────────────────
        try:
            secret_image = lsb.hide(image_path, full_message)
            secret_image.save(output_path, format="PNG")
        except Exception as e:
            raise RuntimeError(f"LSB embedding failed: {e}")

        bits_written = total_bytes_needed * 8
        logger.info(
            f"Embedded: {payload_bytes} bytes payload | "
            f"{bits_written} bits written | "
            f"output={Path(output_path).name}"
        )
        return output_path, bits_written

    @staticmethod
    def extract(image_path: str) -> str:
        """
        Extract a length-prefixed payload from a steg PNG image.

        Process:
        1. Open and validate the image (must be PNG)
        2. Use stegano.lsb.reveal() to read ALL embedded bits
        3. Read the first 4 bytes as the length header
        4. Read exactly that many bytes as the payload
        5. Return the payload string (Base64-encoded encrypted data)

        Args:
            image_path: Path to the steg PNG photo

        Returns:
            The embedded payload string (Base64-encoded encrypted data)

        Raises:
            FileNotFoundError: Image not found
            ValueError: Image not PNG, no steg data found, or extraction failed
            RuntimeError: stegano library error during extraction
        """
        # ── Validate input ───────────────────────────────────────────
        path = Path(image_path)
        if not path.exists():
            raise FileNotFoundError(f"Steg image not found: {image_path}")

        with Image.open(image_path) as img:
            if img.format != "PNG":
                raise ValueError(
                    f"Can only extract from PNG images. Got {img.format}. "
                    "JPEG compression destroys LSB data."
                )

        # ── Extract full message using stegano ───────────────────────
        try:
            full_message = lsb.reveal(image_path)
        except Exception as e:
            raise RuntimeError(f"LSB extraction failed: {e}")

        if not full_message:
            raise ValueError(
                "No steganography data found in this image. "
                "Either the image has no embedded data, or it was saved in a lossy format."
            )

        # ── Parse length header ──────────────────────────────────────
        if len(full_message) < HEADER_SIZE_BYTES:
            raise ValueError(
                f"Extracted data too short to contain length header. "
                f"Got {len(full_message)} chars, need at least {HEADER_SIZE_BYTES}."
            )

        # Decode header bytes back to binary
        try:
            header_bytes = full_message[:HEADER_SIZE_BYTES].encode("latin-1")
            payload_length = struct.unpack(HEADER_FORMAT, header_bytes)[0]
        except Exception as e:
            raise ValueError(f"Failed to parse length header: {e}")

        if payload_length <= 0:
            raise ValueError(f"Invalid payload length in header: {payload_length}")

        # ── Extract exactly payload_length characters ─────────────────
        payload_start = HEADER_SIZE_BYTES
        payload_end = payload_start + payload_length

        if len(full_message) < payload_end:
            raise ValueError(
                f"Extracted data incomplete. "
                f"Header says {payload_length} bytes, but only "
                f"{len(full_message) - HEADER_SIZE_BYTES} bytes available."
            )

        payload = full_message[payload_start:payload_end]

        logger.info(
            f"Extracted: {payload_length} bytes from {path.name} | "
            f"payload_preview={payload[:20]}..."
        )
        return payload

    @staticmethod
    def capacity_check(image_path: str, payload: str) -> dict:
        """
        Check if a photo has enough LSB capacity for a payload.
        Does NOT modify the image. Use for pre-flight checks.

        Returns dict with capacity stats.
        """
        with Image.open(image_path) as img:
            width, height = img.size

        lsb_capacity = (width * height * 3) // 8
        payload_bytes = len(payload.encode("utf-8")) + HEADER_SIZE_BYTES
        fits = payload_bytes <= lsb_capacity

        return {
            "image_path": image_path,
            "image_dimensions": f"{width}x{height}",
            "lsb_capacity_bytes": lsb_capacity,
            "payload_bytes_needed": payload_bytes,
            "payload_fits": fits,
            "usage_percent": round(100 * payload_bytes / lsb_capacity, 2) if lsb_capacity > 0 else 0,
            "bytes_remaining": lsb_capacity - payload_bytes if fits else 0,
        }
