from dataclasses import dataclass


def key_to_led_indices(key: int) -> list[int]:
    """Given a piano key number (0-87), return the corresponding LED indices (between 2 and 141)."""
    octave = key // 12
    note = key % 12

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


@dataclass
class KeyState:
    is_pressed: bool
    velocity: int


def test_key_to_led_indices():
    for i in range(88):
        led_indices = key_to_led_indices(i)
        print(f"Key {i}: LED indices {led_indices}")


if __name__ == "__main__":
    test_key_to_led_indices()
