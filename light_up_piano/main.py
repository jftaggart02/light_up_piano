from dataclasses import dataclass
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


def _validate_keyboard_state(keyboard_state: list[KeyState]) -> None:
    if len(keyboard_state) != 88:
        raise ValueError("Keyboard is not 88 keys long!")


def keyboard_state_to_led_state(keyboard_state: list[KeyState]) -> list[HSV]:
    _validate_keyboard_state(keyboard_state)

    COLOR = 96  # Green
    SATURATION = 255
    BRIGHTNESS = 64

    led_state = [HSV(0, 0, 0) for _ in range(144)]
    for key_idx, key_state in enumerate(keyboard_state):
        if key_state.is_pressed:
            led_indices = key_to_led_indices(key_idx=key_idx)
            for led_idx in led_indices:
                led_state[led_idx] = HSV(hue=COLOR, saturation=SATURATION, value=BRIGHTNESS)
    return led_state


def main():
    PORT = "COM11"
    BAUDRATE = 1000000

    


if __name__ == "__main__":
    main()
