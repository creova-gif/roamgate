"""Simple license feature gate for RoamGate /ee modules."""
import os

def is_ee_enabled() -> bool:
    return bool(os.getenv("ROAMGATE_EE_LICENSE_KEY", "").strip())
