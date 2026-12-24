from dataclasses import dataclass
from time import perf_counter

import mido

from light_up_piano.led_strip import LedStrip, HSV


@dataclass
class KeyState:
    is_pressed: bool
    velocity: int


def key_to_led_indices(key_idx: int) -> list[int]:
    """Given a piano key number (0-87), return the corresponding LED indices (between 2 and 141)."""
    octave = key_idx // 12
    note = key_idx % 12

    if note == 0:  # A
        led_indices = [0, 1]
    elif note == 1:  # Bb
        led_indices =  [2]
    elif note == 2:  # B
        led_indices =  [3, 4]
    elif note == 3:  # C
        led_indices =  [5, 6]
    elif note == 4:  # Db
        led_indices =  [7]
    elif note == 5:  # D
        led_indices =  [8, 9]
    elif note == 6:  # Eb
        led_indices =  [10]
    elif note == 7:  # E
        led_indices =  [11, 12]
    elif note == 8:  # F
        led_indices =  [13, 14]
    elif note == 9:  # Gb
        led_indices =  [15]
    elif note == 10:  # G
        led_indices =  [16, 17]
    else:  # note == 11:  # Ab
        led_indices = [18]

    # Shift the LED indices to the correct octave
    shifted_led_indices = []
    for i in led_indices:
        shifted_led_indices.append((i + octave * 19) + 2)

    return shifted_led_indices


def is_white_key(key_idx: int) -> bool:
    note = key_idx % 12
    if note in {0, 2, 3, 5, 7, 8, 10}:
        return True
    return False


def _validate_keyboard_state(keyboard_state: list[KeyState]) -> None:
    if len(keyboard_state) != 88:
        raise ValueError("Keyboard is not 88 keys long!")


def keyboard_state_to_led_state(led_state: list[HSV], keyboard_state: list[KeyState]) -> None:
    _validate_keyboard_state(keyboard_state)

    # Colors:
    # Cyan: 96
    # Orange: 25
    # Green: 128
    # Red: 0

    START_COLOR_1 = 128  # Cyan
    END_COLOR_1 = 96  # Green
    START_COLOR_2 = 128  # Cyan
    END_COLOR_2 = 96  # Green
    SATURATION = 255
    MAX_BRIGHTNESS = 128
    BRIGHTNESS_FADE_INCREMENT = 5
    COLOR_FADE_INCREMENT_1 = 3  # For cyan to green
    COLOR_FADE_INCREMENT_2 = 3  # For cyan to green

    for key_idx, key_state in enumerate(keyboard_state):
        led_indices = key_to_led_indices(key_idx=key_idx)
        white = is_white_key(key_idx)
        if key_state.is_pressed:
            for led_idx in led_indices:
                if white:
                    led_state[led_idx] = HSV(hue=START_COLOR_1, saturation=SATURATION, value=MAX_BRIGHTNESS)
                else:
                    led_state[led_idx] = HSV(hue=START_COLOR_2, saturation=SATURATION, value=MAX_BRIGHTNESS)
        else:
            for led_idx in led_indices:
                if white:
                    # Fade brightness
                    led_state[led_idx].value = max(led_state[led_idx].value - BRIGHTNESS_FADE_INCREMENT, 0)
                    # Fade color
                    led_state[led_idx].hue = max(led_state[led_idx].hue - COLOR_FADE_INCREMENT_1, END_COLOR_1)
                else:
                    # Fade brightness
                    led_state[led_idx].value = max(led_state[led_idx].value - BRIGHTNESS_FADE_INCREMENT, 0)
                    # Fade color
                    led_state[led_idx].hue = max(led_state[led_idx].hue - COLOR_FADE_INCREMENT_2, END_COLOR_2)


def build_keyboard_state(midi_messages: dict[int, mido.Message]) -> list[KeyState]:
    keyboard_state = [KeyState(is_pressed=False, velocity=0) for _ in range(88)]
    for note, msg in midi_messages.items():
        if 21 <= note <= 108:
            key_idx = note - 21
            if msg.type == "note_on":
                keyboard_state[key_idx] = KeyState(is_pressed=True, velocity=msg.velocity)
            elif msg.type == "note_off":
                keyboard_state[key_idx] = KeyState(is_pressed=False, velocity=0)
    return keyboard_state


def main():
    PORT = "COM11"
    BAUDRATE = 2000000
    TIMER_PERIOD_SEC = 0.01

    # Initialize LED strip object
    led_strip = LedStrip(port=PORT, baudrate=BAUDRATE)

    led_state = [HSV(0, 0, 0) for _ in range(led_strip.num_leds)]

    # Open MIDI port
    midi_port = mido.open_input()

    # Store most recently received MIDI messages keyed by note
    midi_messages: dict[int, mido.Message] = {}

    while True:

        start_time = perf_counter()

        # Collect MIDI messages for TIMER_PERIOD_SEC seconds
        while (perf_counter() - start_time) < TIMER_PERIOD_SEC:
            for msg in midi_port.iter_pending():
                # Only store note_on and note_off messages, since those are the only ones we care about
                if msg.type in ["note_on", "note_off"]:
                    midi_messages[msg.note] = msg
    
        keyboard_state = build_keyboard_state(midi_messages)
        keyboard_state_to_led_state(led_state=led_state, keyboard_state=keyboard_state)
        led_strip.set_all_leds(led_state)


if __name__ == "__main__":
    main()
