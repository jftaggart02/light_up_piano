from dataclasses import dataclass
import serial
from time import sleep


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


@dataclass
class HSV:
    hue: int = 0
    saturation: int = 0
    value: int = 0

    def to_bytes(self) -> bytes:
        return bytes([self.hue, self.saturation, self.value])


def wait_until_arduino_ready(ser: serial.Serial, num_tries: int = 5, ready_msg: str = "READY") -> None:
    for i in range(num_tries):
        # Read a line from the serial buffer
        line_bytes = ser.readline()
        line_str = line_bytes.decode("utf-8")
        line_str = line_str[:-1]  # Remove \n at the end
        if line_str == ready_msg:
            print("Arduino is ready.")
            return
        else:
            print(f"Invalid ready command received. Got {line_str}, expected {ready_msg}.")
            if i < num_tries - 1:
                print("Trying again.")


def update_led_state(ser: serial.Serial, led_state: list[HSV]) -> None:
    for state in led_state:
        ser.write(state.to_bytes())


def test_key_to_led_indices():
    for i in range(88):
        led_indices = key_to_led_indices(i)
        print(f"Key {i}: LED indices {led_indices}")


def test_color_cycle():
    PORT = "COM11"
    BAUDRATE = 2000000
    TIMEOUT = 5.0
    NUM_LEDS = 144
    DELAY_SEC = 0.01

    ser = serial.Serial(port=PORT, baudrate=BAUDRATE, timeout=TIMEOUT)
    wait_until_arduino_ready(ser=ser)

    led_state = [HSV()] * NUM_LEDS

    def set_all_leds(hue: int, saturation: int, value: int):
        for i in range(NUM_LEDS):
            led_state[i] = HSV(hue=hue, saturation=saturation, value=value)
        update_led_state(ser=ser, led_state=led_state)

    while True:
        # Cycle through all colors
        for hue in range(256):
            set_all_leds(hue=hue, saturation=255, value=64)
            sleep(DELAY_SEC)


if __name__ == "__main__":
    # test_key_to_led_indices()
    test_color_cycle()
