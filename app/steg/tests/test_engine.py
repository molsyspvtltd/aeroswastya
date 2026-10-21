# app/steg/tests/test_engine.py
import pytest
import os
import tempfile
from PIL import Image
from app.steg.engine import LSBEngine


def make_test_png(width=800, height=600) -> str:
    """Create a temporary PNG file for testing."""
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
        img = Image.new("RGB", (width, height), color=(128, 64, 200))
        img.save(f.name, format="PNG")
        return f.name


def make_test_jpeg() -> str:
    """Create a temporary JPEG file for testing."""
    with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as f:
        img = Image.new("RGB", (400, 300), color=(100, 150, 200))
        img.save(f.name, format="JPEG")
        return f.name


class TestLSBEngine:

    def test_embed_and_extract_roundtrip(self):
        input_path = make_test_png(800, 600)
        output_path = input_path.replace(".png", "_steg.png")
        payload = "Hello AeroHealth Sentinel — Test Payload 12345"

        try:
            result_path, bits = LSBEngine.embed(input_path, payload, output_path)
            assert os.path.exists(result_path)
            assert bits > 0

            extracted = LSBEngine.extract(result_path)
            assert extracted == payload
        finally:
            for p in [input_path, output_path]:
                if os.path.exists(p):
                    os.unlink(p)

    def test_embed_large_payload(self):
        """Embed a realistic ICD-10 payload (600 chars)."""
        input_path = make_test_png(1920, 1080)
        output_path = input_path.replace(".png", "_steg.png")
        payload = "VERSION:1|CP:2|PNR:AI302|UID:TRV-8821|GEO:1.2860,36.8170|AIRPORT:DXB|TS:1718000000|ICD:A98.4,R50.9,R53.83,M79.3|VITALS:T:38.7,HR:102,RR:18,W:68.0|SWAB:NEG|STATUS:WATCH|AGENT:AGT-042|SIG:a3f8d9e1b2c4f5a6" * 2

        try:
            result_path, bits = LSBEngine.embed(input_path, payload, output_path)
            extracted = LSBEngine.extract(result_path)
            assert extracted == payload
        finally:
            for p in [input_path, output_path]:
                if os.path.exists(p):
                    os.unlink(p)

    def test_jpeg_input_rejected(self):
        jpeg_path = make_test_jpeg()
        output_path = jpeg_path.replace(".jpg", "_steg.png")
        try:
            with pytest.raises(ValueError, match="PNG"):
                LSBEngine.embed(jpeg_path, "test payload", output_path)
        finally:
            if os.path.exists(jpeg_path):
                os.unlink(jpeg_path)

    def test_photo_too_small_raises(self):
        tiny_png = make_test_png(10, 10)
        output_path = tiny_png.replace(".png", "_steg.png")
        try:
            with pytest.raises(ValueError):
                LSBEngine.embed(tiny_png, "even small payload", output_path)
        finally:
            if os.path.exists(tiny_png):
                os.unlink(tiny_png)

    def test_payload_too_large_raises(self):
        small_png = make_test_png(500, 500)
        output_path = small_png.replace(".png", "_steg.png")
        huge_payload = "X" * 200_000  # 200KB payload won't fit in 500x500
        try:
            with pytest.raises(ValueError, match="too large"):
                LSBEngine.embed(small_png, huge_payload, output_path)
        finally:
            if os.path.exists(small_png):
                os.unlink(small_png)

    def test_extract_from_clean_image_raises(self):
        clean_png = make_test_png(800, 600)
        try:
            with pytest.raises((ValueError, RuntimeError)):
                LSBEngine.extract(clean_png)
        finally:
            if os.path.exists(clean_png):
                os.unlink(clean_png)

    def test_capacity_check_accurate(self):
        png_path = make_test_png(1000, 1000)
        try:
            cap = LSBEngine.capacity_check(png_path, "test")
            expected = (1000 * 1000 * 3) // 8
            assert cap["lsb_capacity_bytes"] == expected
            assert cap["payload_fits"] is True
        finally:
            if os.path.exists(png_path):
                os.unlink(png_path)


class TestIntegrityModule:

    def test_hash_consistent(self):
        from app.steg.integrity import PhotoIntegrity
        png_path = make_test_png(800, 600)
        try:
            h1 = PhotoIntegrity.compute_hash(png_path)
            h2 = PhotoIntegrity.compute_hash(png_path)
            assert h1 == h2
            assert len(h1) == 64  # SHA-256 hex = 64 chars
        finally:
            if os.path.exists(png_path):
                os.unlink(png_path)

    def test_modified_file_different_hash(self):
        from app.steg.integrity import PhotoIntegrity
        png_path = make_test_png(800, 600)
        try:
            original_hash = PhotoIntegrity.compute_hash(png_path)
            # Modify the file
            with open(png_path, "ab") as f:
                f.write(b"\x00\x01\x02")
            new_hash = PhotoIntegrity.compute_hash(png_path)
            assert original_hash != new_hash
        finally:
            if os.path.exists(png_path):
                os.unlink(png_path)

    def test_hash_verification_passes(self):
        from app.steg.integrity import PhotoIntegrity
        png_path = make_test_png(800, 600)
        try:
            stored_hash = PhotoIntegrity.compute_hash(png_path)
            is_valid, msg = PhotoIntegrity.verify_hash(png_path, stored_hash)
            assert is_valid is True
        finally:
            if os.path.exists(png_path):
                os.unlink(png_path)

    def test_hash_verification_fails_on_tamper(self):
        from app.steg.integrity import PhotoIntegrity
        png_path = make_test_png(800, 600)
        try:
            stored_hash = PhotoIntegrity.compute_hash(png_path)
            # Tamper with stored hash
            bad_hash = "a" * 64
            is_valid, msg = PhotoIntegrity.verify_hash(png_path, bad_hash)
            assert is_valid is False
            assert "tampered" in msg.lower() or "mismatch" in msg.lower()
        finally:
            if os.path.exists(png_path):
                os.unlink(png_path)

    def test_jpeg_conversion_to_png(self):
        from app.steg.integrity import PhotoIntegrity
        jpeg_path = make_test_jpeg()
        try:
            png_path = PhotoIntegrity.ensure_png(jpeg_path)
            assert png_path.endswith(".png")
            with Image.open(png_path) as img:
                assert img.format == "PNG"
        finally:
            for p in [jpeg_path]:
                if os.path.exists(p):
                    os.unlink(p)
