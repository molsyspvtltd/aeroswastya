"""
Quick Validation Test - No Database Required
Tests core business logic without async database dependencies
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Test that all core modules can be imported"""
    print("✅ Testing imports...")

    try:
        from app.core.config import settings
        assert settings.APP_ENV in ["development", "production"]
        print(f"   ✓ Config loaded: APP_ENV={settings.APP_ENV}")
    except Exception as e:
        print(f"   ✗ Config failed: {e}")
        return False

    try:
        from app.models.db_models import User, UserRole, Checkpoint
        print("   ✓ Models imported successfully")
    except Exception as e:
        print(f"   ✗ Models failed: {e}")
        return False

    try:
        from app.schemas.auth import RegisterRequest, OTPVerifyRequest
        from app.schemas.checkpoint import CheckpointSubmitRequest
        print("   ✓ Schemas imported successfully")
    except Exception as e:
        print(f"   ✗ Schemas failed: {e}")
        return False

    try:
        from app.core.security import generate_otp, hash_password, create_access_token
        print("   ✓ Security module imported")
    except Exception as e:
        print(f"   ✗ Security failed: {e}")
        return False

    return True


def test_icd10_compression():
    """Test ICD-10 compression engine (pure Python logic)"""
    print("\n✅ Testing ICD-10 Compression Engine...")

    try:
        from app.services.icd10_service import ICD10Service

        # Test compression
        test_payload = ICD10Service.compress(
            pnr="TEST001",
            traveler_id=123,
            checkpoint_code="CP1",
            icd10_codes=["A98.4", "R50.9"],
            vitals={"temperature": 38.5, "heart_rate": 95},
            swab_result="NEGATIVE",
            checkpoint_status="AMBER"
        )

        assert "|" in test_payload
        assert "TEST001" in test_payload
        print(f"   ✓ Compressed: {test_payload[:80]}...")

        # Test expansion
        expanded = ICD10Service.expand(test_payload)
        assert expanded["pnr"] == "TEST001"
        assert expanded["traveler_id"] == 123
        assert "A98.4" in expanded["icd10_codes"]
        print(f"   ✓ Expanded successfully: PNR={expanded['pnr']}, traveler_id={expanded['traveler_id']}")

        # Test signature verification (tamper detection)
        try:
            tampered = test_payload.replace("TEST001", "HACK001")
            ICD10Service.expand(tampered)
            print("   ✗ FAILED: Tampered payload should be rejected!")
            return False
        except Exception:
            print("   ✓ Tamper detection working (signature verification)")

        return True

    except Exception as e:
        print(f"   ✗ ICD10 compression failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_security_functions():
    """Test security utilities"""
    print("\n✅ Testing Security Functions...")

    try:
        from app.core.security import (
            generate_otp,
            hash_password,
            verify_password,
            create_access_token,
            derive_steg_key
        )

        # Test OTP generation
        otp = generate_otp(6)
        assert len(otp) == 6
        assert otp.isdigit()
        print(f"   ✓ OTP generated: {otp}")

        # Test password hashing
        password = "test123"
        hashed = hash_password(password)
        assert hashed != password
        assert verify_password(password, hashed)
        print(f"   ✓ Password hashing works")

        # Test JWT creation
        token = create_access_token({"sub": "123", "role": "TRAVELER"})
        assert len(token) > 50
        print(f"   ✓ JWT token created: {token[:40]}...")

        # Test steganography key derivation
        steg_key = derive_steg_key(123, "TEST001")
        assert len(steg_key) == 32  # 32 bytes for AES-256
        print(f"   ✓ Steg key derived: {len(steg_key)} bytes")

        return True

    except Exception as e:
        print(f"   ✗ Security functions failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_ml_bridge():
    """Test ML bridge fallback implementations"""
    print("\n✅ Testing ML Bridge (Fallback Mode)...")

    try:
        from app.ml.ml_bridge import MLBridge

        bridge = MLBridge()
        assert bridge.use_fallback == True
        print(f"   ✓ ML Bridge initialized in fallback mode")

        # Test risk prediction
        result = bridge.predict_risk(
            icd10_codes=["A98.4", "R50.9"],
            vitals={"temperature": 38.5, "heart_rate": 95},
            swab_result="NEGATIVE",
            journey_history=[]
        )

        assert "risk_score" in result
        assert 0.0 <= result["risk_score"] <= 1.0
        print(f"   ✓ Risk prediction: score={result['risk_score']:.2f}, level={result['risk_level']}")

        # Test trend analysis
        trend = bridge.analyse_trends(123, [])
        assert "trend" in trend
        print(f"   ✓ Trend analysis: {trend['trend']}")

        # Test anomaly detection
        anomaly = bridge.detect_anomaly(
            vitals={"temperature": 38.5, "heart_rate": 95},
            traveler_id=123
        )
        assert "anomalies_detected" in anomaly
        print(f"   ✓ Anomaly detection: {anomaly['anomalies_detected']}")

        return True

    except Exception as e:
        print(f"   ✗ ML Bridge failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_steg_stub():
    """Test steganography stub"""
    print("\n✅ Testing Steganography Stub...")

    try:
        from app.steg.steg_stub import StegStub

        stub = StegStub()

        # Test embed trigger
        result = stub.trigger_embed(123, 456, "TEST_PAYLOAD")
        assert result == True
        print(f"   ✓ Embed trigger works (stub mode)")

        # Test extract trigger
        result = stub.trigger_extract(123, "http://example.com/photo.png")
        assert result["success"] == True
        print(f"   ✓ Extract trigger works (stub mode)")

        return True

    except Exception as e:
        print(f"   ✗ Steg stub failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_wearable_simulation():
    """Test wearable data simulation"""
    print("\n✅ Testing Wearable Simulation...")

    try:
        from app.services.wearable_service import WearableSimulator

        # Test healthy profile
        reading = WearableSimulator.generate_reading(profile="HEALTHY")
        assert "heart_rate" in reading
        assert "temperature" in reading
        assert 60 <= reading["heart_rate"] <= 90  # Healthy range
        print(f"   ✓ Healthy profile: HR={reading['heart_rate']}, T={reading['temperature']:.1f}°C")

        # Test critical profile
        reading = WearableSimulator.generate_reading(profile="CRITICAL")
        assert reading["heart_rate"] > 100  # Elevated
        print(f"   ✓ Critical profile: HR={reading['heart_rate']}, T={reading['temperature']:.1f}°C")

        return True

    except Exception as e:
        print(f"   ✗ Wearable simulation failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_ebola_codes():
    """Test Ebola ICD-10 code database"""
    print("\n✅ Testing Ebola ICD-10 Code Database...")

    try:
        from app.services.icd10_service import EBOLA_ICD10_CODES

        assert "A98.4" in EBOLA_ICD10_CODES
        ebola_code = EBOLA_ICD10_CODES["A98.4"]
        assert ebola_code["severity_weight"] == 10.0  # Highest severity
        print(f"   ✓ Ebola code A98.4: {ebola_code['description']}")
        print(f"   ✓ Severity weight: {ebola_code['severity_weight']}/10.0")
        print(f"   ✓ Total Ebola codes: {len(EBOLA_ICD10_CODES)}")

        return True

    except Exception as e:
        print(f"   ✗ Ebola codes failed: {e}")
        return False


def run_all_tests():
    """Run all validation tests"""
    print("=" * 70)
    print("🧪 AEROSHIELD BACKEND - QUICK VALIDATION TEST")
    print("=" * 70)

    tests = [
        ("Module Imports", test_imports),
        ("ICD-10 Compression Engine", test_icd10_compression),
        ("Security Functions", test_security_functions),
        ("ML Bridge (Fallback)", test_ml_bridge),
        ("Steganography Stub", test_steg_stub),
        ("Wearable Simulation", test_wearable_simulation),
        ("Ebola ICD-10 Codes", test_ebola_codes),
    ]

    passed = 0
    failed = 0

    for name, test_func in tests:
        try:
            if test_func():
                passed += 1
            else:
                failed += 1
                print(f"\n❌ {name} FAILED")
        except Exception as e:
            failed += 1
            print(f"\n❌ {name} CRASHED: {e}")
            import traceback
            traceback.print_exc()

    print("\n" + "=" * 70)
    print(f"📊 TEST RESULTS: {passed}/{passed+failed} PASSED")
    if failed == 0:
        print("✅ ALL TESTS PASSED - BACKEND CORE LOGIC VERIFIED!")
    else:
        print(f"❌ {failed} TEST(S) FAILED")
    print("=" * 70)

    return failed == 0


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
