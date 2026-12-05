"""
FM radio - hlavni program (Raspberry Pi Pico W, Si4703, OLED SH1106).

Ovladani:
  potenciometr          - hlasitost
  otaceni enkoderu      - ladeni po 0.1 MHz
  stisk enkoderu        - ulozi aktualni stanici
  dlouhy stisk enkoderu - smaze aktualni stanici z ulozenych
  tlacitko 1 / 2        - predchozi / dalsi ulozena stanice
"""

from time import sleep_ms, ticks_ms, ticks_diff, ticks_add

import config
import storage
from si4703 import Si4703
from display import Display
from inputs import Encoder, Button, Potentiometer
from presets import Presets

SAVE_MESSAGES = {
    "saved": "ULOZENO",
    "exists": "UZ ULOZENO",
    "full": "PLNO",
}


# ---------------------------------------------------------------------------
# Pomocne funkce
# ---------------------------------------------------------------------------
def change_freq(freq, steps):
    """Posune frekvenci o steps kroku, s prechodem pres okraje pasma."""
    freq = round(freq + steps * config.FREQ_STEP, 1)
    if freq > config.FREQ_MAX:
        freq = config.FREQ_MIN
    elif freq < config.FREQ_MIN:
        freq = config.FREQ_MAX
    return freq


def show_message(state, text):
    """Zobrazi hlasku na displeji na MESSAGE_MS milisekund."""
    state["message"] = text
    state["message_until"] = ticks_add(ticks_ms(), config.MESSAGE_MS)


# ---------------------------------------------------------------------------
# Obsluha vstupu (kazda funkce vraci True, kdyz se neco zmenilo)
# ---------------------------------------------------------------------------
def handle_tuning(state, radio, encoder):
    """Otaceni enkoderu -> ladeni frekvence."""
    steps = encoder.read()
    if not steps:
        return False
    state["freq"] = change_freq(state["freq"], steps)
    radio.tune(state["freq"])
    return True


def handle_encoder_button(state, presets, enc_button):
    """Stisk enkoderu -> ulozit stanici, dlouhy stisk -> smazat."""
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
            show_message(state, "SMAZANO")
            storage.save_state(state["freq"], presets.freqs)
        else:
            show_message(state, "NENI ULOZENO")
    return True


def handle_preset_button(state, radio, presets, button, forward):
    """Tlacitko -> dalsi (forward=True) nebo predchozi ulozena stanice."""
    if not button.pressed():
        return False

    if forward:
        target = presets.next_from(state["freq"])
    else:
        target = presets.prev_from(state["freq"])

    if target is None:
        show_message(state, "ZADNE STANICE")
    else:
        state["freq"] = target
        radio.tune(target)
    return True


def handle_volume(radio, pot):
    """Potenciometr -> hlasitost."""
    vol = pot.read_volume()
    if vol == radio.volume:
        return False
    radio.set_volume(vol)
    return True


# ---------------------------------------------------------------------------
# Displej a ukladani
# ---------------------------------------------------------------------------
def expire_message(state, now):
    """Po uplynuti casu hlasku smaze."""
    if state["message"] and ticks_diff(now, state["message_until"]) >= 0:
        state["message"] = None
        state["redraw"] = True


def refresh_display(state, radio, display, presets, now):
    """Prekresli displej pri zmene a jinak kazdych 500 ms (signal, stereo)."""
    if state["redraw"] or ticks_diff(now, state["last_draw"]) > 500:
        rssi, stereo = radio.status()
        display.show(state["freq"], rssi, stereo, radio.volume,
                     presets.label(state["freq"]), state["message"])
        state["last_draw"] = now
        state["redraw"] = False


def autosave(state, presets, now):
    """Frekvenci ulozi 3 s po posledni zmene (setri flash pamet)."""
    if state["unsaved"] and ticks_diff(now, state["last_change"]) > config.SAVE_DELAY_MS:
        storage.save_state(state["freq"], presets.freqs)
        state["unsaved"] = False


# ---------------------------------------------------------------------------
# Hlavni program
# ---------------------------------------------------------------------------
def main():
    # --- inicializace hardwaru ---
    display = Display()
    

    radio = Si4703()
    encoder = Encoder()
    enc_button = Button(config.PIN_ENC_SW)
    btn_prev = Button(config.PIN_BTN1)
    btn_next = Button(config.PIN_BTN2)
    pot = Potentiometer()

    # --- nacteni ulozeneho stavu ---
    freq, saved = storage.load_state()
    presets = Presets(saved)

    radio.tune(freq)
    radio.set_volume(pot.read_volume())

    # --- stav programu ---
    state = {
        "freq": freq,
        "message": None,
        "message_until": 0,
        "last_draw": 0,
        "last_change": ticks_ms(),
        "unsaved": False,
        "redraw": True,
    }

    # --- hlavni smycka ---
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
