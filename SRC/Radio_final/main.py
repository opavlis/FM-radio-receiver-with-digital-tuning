"""
FM radio - main program(Raspberry Pi Pico W, Si4703, OLED SH1106).
MicroPython version v.1.29.0

Control settings:
  potentiometer          - volume
  rotating encoder       - rising or decreasing with step 0.1 MHz
  encoder pressed        - saving actual station 
  long press of encoder  - delete opened station from storage
  button 1 / 2           - previous/new saved station  

 RDS is displayed on display: song name and name of playing station(on set frequency)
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
    "exists": "ALR. SAVED",
    "full": "FULL",
}


# ---------------------------------------------------------------------------
# Helper functions 
# ---------------------------------------------------------------------------
def change_freq(freq, steps):
    """Change frequency and keep it within the FM band."""

    # Calculate new frequency
    freq = round(freq + steps * config.FREQ_STEP, 1)

    # Move to the opposite end of the FM band
    if freq > config.FREQ_MAX:
        freq = config.FREQ_MIN
    elif freq < config.FREQ_MIN:
        freq = config.FREQ_MAX
    return freq


def show_message(state, text):
  """Set a temporary message on the display."""

    # Save message and its expiration time
    state["message"] = text
    state["message_until"] = ticks_add(ticks_ms(), config.MESSAGE_MS)


# ---------------------------------------------------------------------------
# input setting
# ---------------------------------------------------------------------------
def handle_tuning(state, radio, encoder):
    """Change frequency using the rotary encoder."""
    steps = encoder.read()
    if not steps:
        return False

    # Calculate new frequency and tune the radio
    state["freq"] = change_freq(state["freq"], steps)
    radio.tune(state["freq"])
    return True


def handle_encoder_button(state, presets, enc_button):
    """Save or delete a station using the encoder button."""

    # Detect short or long button press
    click = enc_button.click()
    if click is None:
        return False

    if click == "short":

        # Add current frequency to saved stations
        result = presets.add(state["freq"])
        show_message(state, SAVE_MESSAGES[result])

        # Save stations to storage
        if result == "saved":
            storage.save_state(state["freq"], presets.freqs)
    else:  # Long press
        # Remove current frequency from saved stations
        if presets.remove(state["freq"]):
            show_message(state, "DELETED")
            storage.save_state(state["freq"], presets.freqs)
        else:
            show_message(state, "NOT SAVED")
    return True


def handle_preset_button(state, radio, presets, button, forward):
    """Switch between saved stations."""

     # Check if the button was pressed
    if not button.pressed():
        return False

    # Select next or previous saved station
    if forward:
        target = presets.next_from(state["freq"])
    else:
        target = presets.prev_from(state["freq"])

    # Check if a saved station is available
    if target is None:
        show_message(state, "NO STATIONS")
    else:   # Tune the radio to the selected station
        state["freq"] = target
        radio.tune(target)
    return True


def handle_volume(radio, pot):
    """Control volume using the potentiometer."""
    vol = pot.read_volume()
    if vol == radio.volume:
        return False
    radio.set_volume(vol)
    return True


# ---------------------------------------------------------------------------
# Displey and saving 
# ---------------------------------------------------------------------------
def expire_message(state, now):
    """Remove the temporary message after a set time."""

    # Check if the message has expired
    if state["message"] and ticks_diff(now, state["message_until"]) >= 0:
        state["message"] = None
        state["redraw"] = True


def refresh_display(state, radio, display, presets, now):
    """Refresh the display when needed or after 200 ms."""
    if state["redraw"] or ticks_diff(now, state["last_draw"]) > 200:
      
        # Read signal strength and stereo status
        rssi, stereo = radio.status()
        # Display frequency, signal, volume, presets and RDS data
        display.show(state["freq"], rssi, stereo, radio.volume,
                     presets.label(state["freq"]), state["message"],
                     radio.ps, radio.rt)
        state["last_draw"] = now
        state["redraw"] = False


def autosave(state, presets, now):
     """Automatically save the current state after a set delay."""
    if state["unsaved"] and ticks_diff(now, state["last_change"]) > config.SAVE_DELAY_MS:
        storage.save_state(state["freq"], presets.freqs)
        state["unsaved"] = False


# ---------------------------------------------------------------------------
# main program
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

    # Load last frequency and saved stations from storage
    freq, saved = storage.load_state()
    presets = Presets(saved)

    # Set initial frequency and volume
    radio.tune(freq)
    radio.set_volume(pot.read_volume())

    # Initialize program state
    state = {
        "freq": freq,
        "message": None,
        "message_until": 0,
        "last_draw": 0,
        "last_change": ticks_ms(),
        "unsaved": False,
        "redraw": True,
    }

    # Main program loop
    try:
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

            if radio.poll_rds():          # new song name and station come
                state["redraw"] = True

            now = ticks_ms()
            if changed:
                state["last_change"] = now
                state["unsaved"] = True
                state["redraw"] = True

            expire_message(state, now)
            refresh_display(state, radio, display, presets, now)
            autosave(state, presets, now)

            sleep_ms(20)
            
    except KeyboardInterrupt:
        print("\nProgram stopped. Exiting...")

if __name__ == "__main__":
    main()
