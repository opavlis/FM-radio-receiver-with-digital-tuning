"""Saving and loading the last radio state."""

import json
import config


def load_state():
    """Load the last frequency and saved stations."""

    # Set default frequency and empty preset list
    freq = config.DEFAULT_FREQ
    presets = []
    try:
        # Open and read the JSON file
        with open(config.STATE_FILE) as f:
            data = json.load(f)

        # Convert saved frequency to a float
        f_val = float(data.get("freq", freq))

        # Check if the frequency is within the FM band
        if config.FREQ_MIN <= f_val <= config.FREQ_MAX:
            freq = round(f_val, 1)

        # Load saved stations
        for p in data.get("presets", []):
            p = float(p)

             # Add only valid frequencies to the preset list
            if config.FREQ_MIN <= p <= config.FREQ_MAX:
                presets.append(round(p, 1))
    except Exception:
        pass
    return freq, presets


def save_state(freq, presets):
    """Save the current frequency and saved stations."""
    try:
        # Open the JSON file in write mode
        with open(config.STATE_FILE, "w") as f:

            # Save frequency and presets to the file
            json.dump({"freq": freq, "presets": presets}, f)
    except Exception as e:
        print("Saving failed:", e)
