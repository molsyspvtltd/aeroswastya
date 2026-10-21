# app/steg/tests/test_payload.py
import pytest
from app.steg.payload import PayloadBuilder, StegPayload


MASTER_SECRET = "test-master-secret-payload"


class TestPayloadBuild:

    def _sample_payload(self):
        return StegPayload(
            checkpoint_number=1,
            pnr="AI302",
            traveler_uid="TRV-8821",
            geo_latitude=1.2860,
            geo_longitude=36.8170,
            airport_code="NBO",
            timestamp=1718000000,
            icd10_codes=["A98.4", "R50.9", "R53.83"],
            temperature=38.7,
            heart_rate=102,
            respiration_rate=18,
            weight=68.0,
            swab_result="NEG",
            status="WATCH",
            agent_id="AGT-042",
        )

    def test_build_returns_string(self):
        p = self._sample_payload()
        result = PayloadBuilder.build(p, MASTER_SECRET)
        assert isinstance(result, str)

    def test_build_contains_required_fields(self):
        p = self._sample_payload()
        result = PayloadBuilder.build(p, MASTER_SECRET)
        assert "VERSION:1" in result
        assert "PNR:AI302" in result
        assert "UID:TRV-8821" in result
        assert "AIRPORT:NBO" in result
        assert "A98.4" in result
        assert "SIG:" in result

    def test_build_parse_roundtrip(self):
        p = self._sample_payload()
        payload_str = PayloadBuilder.build(p, MASTER_SECRET)
        recovered = PayloadBuilder.parse(payload_str, MASTER_SECRET)

        assert recovered.pnr == p.pnr
        assert recovered.airport_code == p.airport_code
        assert recovered.temperature == p.temperature
        assert recovered.heart_rate == p.heart_rate
        assert recovered.swab_result == p.swab_result
        assert "A98.4" in recovered.icd10_codes

    def test_tampered_payload_rejected(self):
        p = self._sample_payload()
        payload_str = PayloadBuilder.build(p, MASTER_SECRET)
        tampered = payload_str.replace("T:38.7", "T:36.0")
        with pytest.raises(ValueError, match="signature"):
            PayloadBuilder.parse(tampered, MASTER_SECRET)

    def test_wrong_secret_rejected(self):
        p = self._sample_payload()
        payload_str = PayloadBuilder.build(p, MASTER_SECRET)
        with pytest.raises(ValueError):
            PayloadBuilder.parse(payload_str, "wrong-secret")

    def test_missing_pnr_raises(self):
        p = self._sample_payload()
        p.pnr = ""
        with pytest.raises(ValueError, match="PNR"):
            PayloadBuilder.build(p, MASTER_SECRET)

    def test_payload_size_is_small(self):
        p = self._sample_payload()
        payload_str = PayloadBuilder.build(p, MASTER_SECRET)
        size = len(payload_str.encode("utf-8"))
        assert size < 1024, f"Payload should be under 1KB, got {size} bytes"


class TestPayloadParsing:

    def test_empty_payload_raises(self):
        with pytest.raises(ValueError):
            PayloadBuilder.parse("", MASTER_SECRET)

    def test_malformed_payload_raises(self):
        with pytest.raises(ValueError):
            PayloadBuilder.parse("NOT|A|VALID|PAYLOAD", MASTER_SECRET)
