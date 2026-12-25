"""Optional advice; malformed registry never disables the existing monitor."""
from auto_advisory import notification
from registry import load_registry

def enrich(body, raw_registry, url, original):
    try:
        return notification(body, load_registry(raw_registry), url, original)
    except Exception:
        return original
