# smoke_test_steg.py — run with: python smoke_test_steg.py
"""
Smoke test: runs the full steg pipeline without the database.
Creates a test PNG, embeds a payload, extracts it, and verifies correctness.
"""
import os
import tempfile
from PIL import Image
from app.steg.payload import PayloadBuilder, StegPayload
from app.steg.crypto import StegCrypto
from app.steg.engine import LSBEngine
from app.steg.integrity import PhotoIntegrity

MASTER_SECRET = "smoke-test-secret-not-for-production"
TRAVELER_ID = "TRV-SMOKE-001"
PNR = "AI302"

print("=" * 60)
print("AeroHealth Sentinel — Steganography Smoke Test")
print("=" * 60)

# Step 1: Create a test photo
print("\n[1] Creating test PNG photo (1920x1080)...")
with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
    img = Image.new("RGB", (1920, 1080), color=(73, 109, 137))
    img.save(f.name, format="PNG")
    photo_path = f.name
print(f"    Photo created: {photo_path}")

# Step 2: Build payload
print("\n[2] Building ICD-10 payload...")
p = StegPayload(
    checkpoint_number=1,
    pnr=PNR,
    traveler_uid=TRAVELER_ID,
    geo_latitude=1.2860,
    geo_longitude=36.8170,
    airport_code="NBO",
    icd10_codes=["A98.4", "R50.9", "R53.83"],
    temperature=38.7,
    heart_rate=102,
    respiration_rate=18,
    weight=68.0,
    swab_result="NEG",
    status="WATCH",
    agent_id="AGT-042",
)
payload_str = PayloadBuilder.build(p, MASTER_SECRET)
print(f"    Payload: {len(payload_str)} bytes")
print(f"    Preview: {payload_str[:80]}...")

# Step 3: Encrypt
print("\n[3] Encrypting payload (AES-256-GCM)...")
encrypted = StegCrypto.encrypt_and_encode(payload_str, TRAVELER_ID, PNR, MASTER_SECRET)
print(f"    Encrypted: {len(encrypted)} chars (Base64)")

# Step 4: Capacity check
print("\n[4] Checking photo capacity...")
cap = LSBEngine.capacity_check(photo_path, encrypted)
print(f"    Photo capacity: {cap['lsb_capacity_bytes']:,} bytes")
print(f"    Payload needs:  {cap['payload_bytes_needed']:,} bytes")
print(f"    Usage:          {cap['usage_percent']}%")
assert cap["payload_fits"], "Payload does not fit!"
print("    [OK] Payload fits")

# Step 5: Embed
print("\n[5] Embedding into photo (LSB steganography)...")
output_path = photo_path.replace(".png", "_steg.png")
result_path, bits = LSBEngine.embed(photo_path, encrypted, output_path)
print(f"    Output: {result_path}")
print(f"    Bits written: {bits:,}")

# Step 6: Compute integrity hash
print("\n[6] Computing integrity hash...")
hash_val = PhotoIntegrity.compute_hash(result_path)
print(f"    SHA-256: {hash_val}")

# Step 7: Verify integrity
print("\n[7] Verifying integrity...")
is_valid, msg = PhotoIntegrity.verify_hash(result_path, hash_val)
print(f"    Valid: {is_valid} | {msg}")
assert is_valid

# Step 8: Extract
print("\n[8] Extracting from steg photo...")
extracted_encoded = LSBEngine.extract(result_path)
print(f"    Extracted: {len(extracted_encoded)} chars")
assert extracted_encoded == encrypted, "Extracted data does not match embedded data!"
print("    [OK] Extraction matches embedding")

# Step 9: Decrypt
print("\n[9] Decrypting extracted payload...")
decrypted = StegCrypto.decode_and_decrypt(extracted_encoded, TRAVELER_ID, PNR, MASTER_SECRET)
print(f"    Decrypted: {len(decrypted)} chars")
assert decrypted == payload_str, "Decrypted data does not match original!"
print("    [OK] Decryption matches original payload")

# Step 10: Parse and verify
print("\n[10] Parsing and verifying payload signature...")
recovered = PayloadBuilder.parse(decrypted, MASTER_SECRET)
assert recovered.pnr == PNR
assert recovered.airport_code == "NBO"
assert recovered.temperature == 38.7
assert recovered.heart_rate == 102
assert "A98.4" in recovered.icd10_codes
print(f"    [OK] PNR: {recovered.pnr}")
print(f"    [OK] Airport: {recovered.airport_code}")
print(f"    [OK] Temperature: {recovered.temperature}°C")
print(f"    [OK] Heart rate: {recovered.heart_rate} bpm")
print(f"    [OK] ICD-10 codes: {recovered.icd10_codes}")
print(f"    [OK] Swab: {recovered.swab_result}")
print(f"    [OK] Signature: VALID")

# Cleanup
os.unlink(photo_path)
os.unlink(result_path)

print("\n" + "=" * 60)
print("[OK] ALL 10 SMOKE TEST STEPS PASSED")
print("Steganography module is working correctly.")
print("=" * 60)
