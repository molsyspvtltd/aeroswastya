# app/steg/__init__.py
"""
AeroHealth Sentinel — Steganography Module
COMPANY CONFIDENTIAL — DO NOT SHARE

Public interface:
    StegService  — main orchestration service
    StegPayload  — payload dataclass
    router       — FastAPI router (internal endpoints only)
"""

# Lazy imports to avoid database initialization at module level (for testing)
def __getattr__(name):
    if name == "StegService":
        from app.steg.steg_service import StegService
        return StegService
    elif name == "StegPayload":
        from app.steg.payload import StegPayload
        return StegPayload
    elif name == "PayloadBuilder":
        from app.steg.payload import PayloadBuilder
        return PayloadBuilder
    elif name == "router":
        from app.steg.steg_router import router
        return router
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

__all__ = ["StegService", "StegPayload", "PayloadBuilder", "router"]
