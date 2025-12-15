import json
from pathlib import Path
from typing import Dict, Any, List

PROFILES_DIR = Path(__file__).parent / "profiles"

def load_profiles() -> Dict[str, Dict[str, Any]]:
    profiles: Dict[str, Dict[str, Any]] = {}
    for p in PROFILES_DIR.glob("*.json"):
        data = json.loads(p.read_text(encoding="utf-8"))
        key = data["key"]
        profiles[key] = data
    return profiles

def list_fields(profiles: Dict[str, Dict[str, Any]]) -> List[Dict[str, str]]:
    return [{"key": k, "label": v.get("label", k)} for k, v in profiles.items()]
