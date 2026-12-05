"""
FM radio - main program (Raspberry Pi Pico W, Si4703, OLED SH1106).

Controls:
  potentiometer         - volume
  encoder rotation      - tuning in 0.1 MHz steps
  encoder press         - saves current station
  encoder long press    - deletes current station from saved
  button 1 / 2          - previous / next saved station
"""

from time import sleep_ms, ticks_ms, ticks_diff, ticks_add

import config
import storage
from si4703 import Si4703
from display import Display
from inputs import Encoder, Button, Potentiometer
from presets import Presets

SAVE_MESSAGES = {
    "saved": "SAVED",
    "exists": "ALREADY SAVED",
    "full": "FULL",
}


# ---------------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------------
def change_freq(freq, steps):
    """Shifts the frequency by steps, wrapping around band edges."""
    freq = round(freq + steps * config.FREQ_STEP, 1)
    if freq > config.FREQ_MAX:
        freq = config.FREQ_MIN
    elif freq < config.FREQ_MIN:
        freq = config.FREQ_MAX
    return freq


def show_message(state, text):
    """Displays a message on the screen for MESSAGE_MS milliseconds."""
    state["message"] = text
    state["message_until"] = ticks_add(ticks_ms(), config.MESSAGE_MS)


# ---------------------------------------------------------------------------
# Input handling (each function returns True if something changed)
# ---------------------------------------------------------------------------
def handle_tuning(state, radio, encoder):
    """Encoder rotation -> frequency tuning."""
    steps = encoder.read()
    if not steps:
        return False
    state["freq"] = change_freq(state["freq"], steps)
    radio.tune(state["freq"])
    return True


def handle_encoder_button(state, presets, enc_button):
    """Encoder press -> save station, long press -> delete."""
    click = enc_button.click()
    if click is None:
        return False

    if click == "short":
        result = presets.add(state["freq"])
        show_message(state, SAVE_MESSAGES[result])
        if result == "saved":
            storage.save_state(state["freq"], presets.freqs)
    else:  # "long"
        if presets.remove(state["freq"]):
            show_message(state, "DELETED")
            storage.save_state(state["freq"], presets.freqs)
        else:
            show_message(state, "NOT SAVED)
    return True


def handle_preset_button(state, radio, presets, button, forward):
    """Button -> next (forward=True) or previous saved station."""
    if not button.pressed():
        return False

    if forward:
        target = presets.next_from(state["freq"])
    else:
        target = presets.prev_from(state["freq"])

    if target is None:
        show_message(state, "NO STATIONS")
    else:
        state["freq"] = target
        radio.tune(target)
    return True


def handle_volume(radio, pot):
    """Potentiometer -> volume."""
    vol = pot.read_volume()
    if vol == radio.volume:
        return False
    radio.set_volume(vol)
    return True


# ---------------------------------------------------------------------------
# Display and saving
# ---------------------------------------------------------------------------
def expire_message(state, now):
    """Clears the message after the timeout expires."""
    if state["message"] and ticks_diff(now, state["message_until"]) >= 0:
        state["message"] = None
        state["redraw"] = True


def refresh_display(state, radio, display, presets, now):
    """Redraws the display on change and otherwise every 500 ms (signal, stereo)."""
    if state["redraw"] or ticks_diff(now, state["last_draw"]) > 500:
        rssi, stereo = radio.status()
        display.show(state["freq"], rssi, stereo, radio.volume,
                     presets.label(state["freq"]), state["message"])
        state["last_draw"] = now
        state["redraw"] = False


def autosave(state, presets, now):
    """Saves the frequency 3 s after the last change (saves flash memory)."""
    if state["unsaved"] and ticks_diff(now, state["last_change"]) > config.SAVE_DELAY_MS:
        storage.save_state(state["freq"], presets.freqs)
        state["unsaved"] = False


# ---------------------------------------------------------------------------
# Main program
# ---------------------------------------------------------------------------
def main():
    # --- hardware initialization ---
    display = Display()
    

    radio = Si4703()
    encoder = Encoder()
    enc_button = Button(config.PIN_ENC_SW)
    btn_prev = Button(config.PIN_BTN1)
    btn_next = Button(config.PIN_BTN2)
    pot = Potentiometer()

    # --- load saved state ---
    freq, saved = storage.load_state()
    presets = Presets(saved)

    radio.tune(freq)
    radio.set_volume(pot.read_volume())

    # --- program state ---
    state = {
        "freq": freq,
        "message": None,
        "message_until": 0,
        "last_draw": 0,
        "last_change": ticks_ms(),
        "unsaved": False,
        "redraw": True,
    }

    # --- main loop ---
    while True:
        changed = False

        if handle_tuning(state, radio, encoder):
            changed = True
        if handle_encoder_button(state, presets, enc_button):
            changed = True
        if handle_preset_button(state, radio, presets, btn_prev, False):
            changed = True
        if handle_preset_button(state, radio, presets, btn_next, True):
            changed = True
        if handle_volume(radio, pot):
            changed = True

        now = ticks_ms()
        if changed:
            state["last_change"] = now
            state["unsaved"] = True
            state["redraw"] = True

        expire_message(state, now)
        refresh_display(state, radio, display, presets, now)
        autosave(state, presets, now)

        sleep_ms(20)


main()