from dataclasses import dataclass
import argparse

import mido

from light_up_piano.led_strip import LedStrip, HSV


@dataclass
class KeyState:
    is_pressed: bool
    velocity: int


def clip_int(value: int, min_value: int, max_value: int) -> int:
    return max(min(value, max_value), min_value)


@dataclass
class ColorEffectParams:
    start_color: int = 128
    end_color: int = 96
    saturation: int = 255
    max_brightness: int = 128
    brightness_fade_increment: int = 5
    color_fade_increment: int = 3

    def __post_init__(self) -> None:

        # Brightness fade increment must be postiive
        if self.brightness_fade_increment < 0:
            self.brightness_fade_increment = self.brightness_fade_increment * -1

        # For now, color fade increment must be positive
        if self.color_fade_increment < 0:
            self.color_fade_increment = self.color_fade_increment * -1

        # All fields must be between 0 and 255
        self.start_color = clip_int(self.start_color, 0, 255)
        self.end_color = clip_int(self.end_color, 0, 255)
        self.saturation = clip_int(self.saturation, 0, 255)
        self.max_brightness = clip_int(self.max_brightness, 0, 255)
        self.brightness_fade_increment = clip_int(self.brightness_fade_increment, 0, 255)
        self.color_fade_increment = clip_int(self.color_fade_increment, 0, 255)

        # For now, start color must be greater than end color
        if self.start_color < self.end_color:
            raise ValueError("Start color must be greater than end color (this will be fixed in a future release).")


def key_to_led_indices(key_idx: int) -> list[int]:
    """Given a piano key number (0-87), return the corresponding LED indices (between 2 and 141)."""

    # Determine note and octave.
    octave = key_idx // 12
    note = key_idx % 12

    # Determine LED indices in first octave based on the note in the first octave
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


def keyboard_state_to_led_state(
    led_state: list[HSV], 
    keyboard_state: list[KeyState], 
    params_white: ColorEffectParams,
    params_black: ColorEffectParams,
) -> None:
    # Ensure keyboard state has the correct number of keys
    _validate_keyboard_state(keyboard_state)

    # For each key on the keyboard
    for key_idx, key_state in enumerate(keyboard_state):

        # Determine the corresponding LEDs on the light strip
        led_indices = key_to_led_indices(key_idx=key_idx)

        # Determine if the key is a white or black key
        white = is_white_key(key_idx)

        # If the key is pressed, light it up full brightness in the start color
        if key_state.is_pressed:
            for led_idx in led_indices:

                # Color and brightness depend on whether the key is white or black
                if white:
                    led_state[led_idx] = HSV(
                        hue=params_white.start_color, 
                        saturation=params_white.saturation, 
                        value=params_white.max_brightness,
                    )
                else:
                    led_state[led_idx] = HSV(
                        hue=params_black.start_color, 
                        saturation=params_black.saturation, 
                        value=params_black.max_brightness,
                    )

        # If the key has been released, decrease the brightness and shift the color towards the end color
        else:
            for led_idx in led_indices:

                # Brightness and color fade effects depend on whether the key is white or black
                if white:
                    led_state[led_idx].value = max(led_state[led_idx].value - params_white.brightness_fade_increment, 0)
                    led_state[led_idx].hue = max(led_state[led_idx].hue - params_white.color_fade_increment, params_white.end_color)
                else:
                    led_state[led_idx].value = max(led_state[led_idx].value - params_black.brightness_fade_increment, 0)
                    led_state[led_idx].hue = max(led_state[led_idx].hue - params_black.color_fade_increment, params_black.end_color)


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


def run_light_up_piano(
    port: str,
    baudrate: int,
    color_effect_params_white: ColorEffectParams,
    color_effect_params_black: ColorEffectParams,
    reverse_keyboard: bool,
) -> None:
    
    # Initialize LED strip object
    led_strip = LedStrip(port=port, baudrate=baudrate)

    # Create initial LED state (all LEDs off)
    led_state = [HSV(0, 0, 0) for _ in range(led_strip.num_leds)]

    # Open MIDI port
    midi_port = mido.open_input()

    # Store most recently received MIDI messages keyed by note
    midi_messages: dict[int, mido.Message] = {}

    # Main loop
    while True:

        # Store all MIDI messages received so far
        for msg in midi_port.iter_pending():
            # Only store note_on and note_off messages, since those are the only ones we care about for now
            if msg.type in ["note_on", "note_off"]:
                midi_messages[msg.note] = msg

        # Based on the most recently received MIDI messages, determine the state of the keyboard
        keyboard_state = build_keyboard_state(midi_messages)

        # Reverse the keyboard if specified
        if reverse_keyboard:
            keyboard_state.reverse()

        # Based on the current state of the LEDs and the state of the keyboard, update the state of the LEDs
        keyboard_state_to_led_state(
            led_state=led_state, 
            keyboard_state=keyboard_state, 
            params_white=color_effect_params_white, 
            params_black=color_effect_params_black,
        )

        # Tell the arduino to update the LEDs
        led_strip.set_all_leds(led_state)


def main() -> None:
    arg_parser = argparse.ArgumentParser(description="Run the light up piano code.")
    arg_parser.add_argument("port", type=str, required=True, help="The port the Arduino is plugged into.")
    args = arg_parser.parse_args()

    color_effect_params = ColorEffectParams(
        start_color=128,
        end_color=96,
        saturation=255,
        max_brightness=128,
        brightness_fade_increment=5,
        color_fade_increment=3,
    )

    run_light_up_piano(
        port=args.port, 
        baudrate=2000000,
        color_effect_params_black=color_effect_params,
        color_effect_params_white=color_effect_params,
        reverse_keyboard=True,
    )

if __name__ == "__main__":
    main()
