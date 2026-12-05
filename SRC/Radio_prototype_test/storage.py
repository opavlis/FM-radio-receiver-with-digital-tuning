"""Ulozeni a nacteni stavu (posledni frekvence + predvolby)."""

import json
import config


def load_state():
    """Vraci (freq, seznam_predvoleb)."""
    freq = config.DEFAULT_FREQ
    presets = []
    try:
        with open(config.STATE_FILE) as f:
            data = json.load(f)
        f_val = float(data.get("freq", freq))
        if config.FREQ_MIN <= f_val <= config.FREQ_MAX:
            freq = round(f_val, 1)
        for p in data.get("presets", []):
            p = float(p)
            if config.FREQ_MIN <= p <= config.FREQ_MAX:
                presets.append(round(p, 1))
    except Exception:
        pass
    return freq, presets


def save_state(freq, presets):
    try:
        with open(config.STATE_FILE, "w") as f:
            json.dump({"freq": freq, "presets": presets}, f)
    except Exception as e:
        print("Ulozeni selhalo:", e)
