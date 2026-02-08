import json
import os

DEFAULTS = {
    "allow_negative_stock": False,
    "register_with_name_only": False,
    "allow_guest_orders": True
}

SETTINGS_FILE = os.path.join(os.path.dirname(__file__), "pdv_settings.json")


def _load_all():
    try:
        if os.path.exists(SETTINGS_FILE):
            with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict):
                    return {**DEFAULTS, **data}
        return DEFAULTS.copy()
    except Exception:
        return DEFAULTS.copy()


def get_setting(key, default=None):
    data = _load_all()
    return data.get(key, DEFAULTS.get(key) if default is None else default)


def set_setting(key, value):
    data = _load_all()
    data[key] = value
    try:
        with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return True
    except Exception:
        return False


def get_all_settings():
    return _load_all()
