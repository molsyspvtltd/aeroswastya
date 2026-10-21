# app/steg/tests/test_crypto.py
import pytest
from app.steg.crypto import StegCrypto


MASTER_SECRET = "test-master-secret-never-use-in-production"
TRAVELER_ID = "TRV-8821"
PNR = "AI302"
ALT_PNR = "AI999"


class TestKeyDerivation:

    def test_derive_key_returns_32_bytes(self):
        key = StegCrypto.derive_key(TRAVELER_ID, PNR, MASTER_SECRET)
        assert len(key) == 32, f"Expected 32 bytes, got {len(key)}"

    def test_derive_key_is_deterministic(self):
        key1 = StegCrypto.derive_key(TRAVELER_ID, PNR, MASTER_SECRET)
        key2 = StegCrypto.derive_key(TRAVELER_ID, PNR, MASTER_SECRET)
        assert key1 == key2, "Same inputs must always produce same key"

    def test_different_pnr_produces_different_key(self):
        key1 = StegCrypto.derive_key(TRAVELER_ID, PNR, MASTER_SECRET)
        key2 = StegCrypto.derive_key(TRAVELER_ID, ALT_PNR, MASTER_SECRET)
        assert key1 != key2, "Different PNR must produce different key"

    def test_different_traveler_produces_different_key(self):
        key1 = StegCrypto.derive_key("TRV-001", PNR, MASTER_SECRET)
        key2 = StegCrypto.derive_key("TRV-002", PNR, MASTER_SECRET)
        assert key1 != key2, "Different traveler IDs must produce different keys"

    def test_different_master_secret_produces_different_key(self):
        key1 = StegCrypto.derive_key(TRAVELER_ID, PNR, "secret-A")
        key2 = StegCrypto.derive_key(TRAVELER_ID, PNR, "secret-B")
        assert key1 != key2, "Different master secrets must produce different keys"

    def test_empty_traveler_id_raises(self):
        with pytest.raises(ValueError):
            StegCrypto.derive_key("", PNR, MASTER_SECRET)

    def test_empty_pnr_raises(self):
        with pytest.raises(ValueError):
            StegCrypto.derive_key(TRAVELER_ID, "", MASTER_SECRET)


class TestEncryptDecrypt:

    def test_encrypt_produces_bytes(self):
        key = StegCrypto.derive_key(TRAVELER_ID, PNR, MASTER_SECRET)
        ct = StegCrypto.encrypt("hello world", key)
        assert isinstance(ct, bytes)
        assert len(ct) > 12, "Ciphertext must be longer than IV (12 bytes)"

    def test_encrypt_decrypt_roundtrip(self):
        plaintext = "VERSION:1|PNR:AI302|UID:TRV-8821|VITALS:T:38.7,HR:102"
        key = StegCrypto.derive_key(TRAVELER_ID, PNR, MASTER_SECRET)
        ciphertext = StegCrypto.encrypt(plaintext, key)
        recovered = StegCrypto.decrypt(ciphertext, key)
        assert recovered == plaintext

    def test_encrypt_is_non_deterministic(self):
        """Each encryption produces different ciphertext (random IV)."""
        key = StegCrypto.derive_key(TRAVELER_ID, PNR, MASTER_SECRET)
        ct1 = StegCrypto.encrypt("same message", key)
        ct2 = StegCrypto.encrypt("same message", key)
        assert ct1 != ct2, "Encryption must be non-deterministic (random IV)"

    def test_wrong_key_fails_decryption(self):
        key1 = StegCrypto.derive_key(TRAVELER_ID, PNR, MASTER_SECRET)
        key2 = StegCrypto.derive_key(TRAVELER_ID, ALT_PNR, MASTER_SECRET)
        ciphertext = StegCrypto.encrypt("secret data", key1)
        with pytest.raises(Exception):  # InvalidTag or similar
            StegCrypto.decrypt(ciphertext, key2)

    def test_tampered_ciphertext_fails(self):
        key = StegCrypto.derive_key(TRAVELER_ID, PNR, MASTER_SECRET)
        ciphertext = bytearray(StegCrypto.encrypt("original data", key))
        # Flip a bit in the ciphertext (after the IV)
        ciphertext[15] ^= 0xFF
        with pytest.raises(Exception):
            StegCrypto.decrypt(bytes(ciphertext), key)


class TestFullPipeline:

    def test_encrypt_encode_decode_decrypt_roundtrip(self):
        plaintext = "VERSION:1|PNR:AI302|UID:TRV-8821|CP:1|AIRPORT:NBO|SIG:abcdef1234567890"
        encoded = StegCrypto.encrypt_and_encode(plaintext, TRAVELER_ID, PNR, MASTER_SECRET)
        assert isinstance(encoded, str)
        recovered = StegCrypto.decode_and_decrypt(encoded, TRAVELER_ID, PNR, MASTER_SECRET)
        assert recovered == plaintext

    def test_wrong_pnr_in_decode_fails(self):
        plaintext = "test payload"
        encoded = StegCrypto.encrypt_and_encode(plaintext, TRAVELER_ID, PNR, MASTER_SECRET)
        with pytest.raises(Exception):
            StegCrypto.decode_and_decrypt(encoded, TRAVELER_ID, ALT_PNR, MASTER_SECRET)
