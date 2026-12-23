from light_up_piano.main import key_to_led_indices
from light_up_piano.led_strip import LedStrip, HSV
from time import perf_counter


def test_color_cycle():
    PORT = "COM11"
    BAUDRATE = 2000000

    led_strip = LedStrip(
        port=PORT,
        baudrate=BAUDRATE,
    )

    def set_all_leds(hue: int, saturation: int, value: int):
        led_state = []
        for _ in range(led_strip.num_leds):
            led_state.append(HSV(hue=hue, saturation=saturation, value=value))
        led_strip.set_all_leds(led_state)

    while True:
        # Cycle through all colors
        start_time = perf_counter()
        for hue in range(256):
            set_all_leds(hue=hue, saturation=255, value=64)
        end_time = perf_counter()
        elapsed_time = end_time - start_time
        time_per_update = elapsed_time / 256
        update_hz = 1 / time_per_update
        print(f"Time to cycle through all colors: {elapsed_time} seconds.")
        print(f"Time per LED udpate: {time_per_update} seconds ({update_hz} Hz).")


def test_key_to_led_indices():
    for i in range(88):
        led_indices = key_to_led_indices(i)
        print(f"Key {i}: LED indices {led_indices}")


if __name__ == "__main__":
    test_key_to_led_indices()
    test_color_cycle()
