from dataclasses import dataclass
import serial
from time import sleep, perf_counter


@dataclass
class HSV:
    hue: int = 0
    saturation: int = 0
    value: int = 0

    def to_bytes(self) -> bytes:
        return bytes([self.hue, self.saturation, self.value])


class LedStrip:
    def __init__(self, 
        port: str,
        baudrate: int,
        timeout_sec: float = 1.0, 
        num_leds: int = 144, 
        num_chunks: int = 9, 
        initial_state: list[HSV] | None = None,
        ack_msg: str = "ACK",
    ) -> None:
        
        # Open serial connection and wait for ack signal
        self.ser = serial.Serial(port=port, baudrate=baudrate, timeout=timeout_sec)
        self.ack_msg = ack_msg
        self._wait_for_ack()

        self.num_leds = num_leds

        # Calculate number of bytes needed to send entire LED state
        self.total_message_bytes = self.num_leds * 3

        # Ensure num_bytes is evenly divisible by num_chunks
        if self.total_message_bytes % num_chunks != 0:
            raise ValueError(f"Invalid num_chunks. Total number of message bytes ({self.total_message_bytes}) is not divisible by {num_chunks}")
        
        # Ensure number of LEDs is evenly divisible by num_chunks
        if self.num_leds % num_chunks != 0:
            raise ValueError(f"Invalid num_chunks. Total number of leds {self.num_leds} is not divisible by {num_chunks}.")
        
        self.num_chunks = num_chunks

        # Ensure number of bytes per chunk is small enough to fit in Arduino buffer
        self.bytes_per_chunk = self.total_message_bytes // self.num_chunks
        if self.bytes_per_chunk > 63:
            raise ValueError(f"Bytes per chunk {self.bytes_per_chunk} than arduino buffer size of 63 bytes.")
        
        # Calculate number of LEDs per chunk
        self.leds_per_chunk = self.num_leds // self.num_chunks

        # Set initial state if one is provided, otherwise initialize to all LEDs being off
        if initial_state is not None:
            self._validate_led_state(initial_state)
            self.state = initial_state
        else:
            self.state = [HSV(0, 0, 0) for _ in range(self.num_leds)]

    def _validate_led_state(self, led_state: list[HSV]) -> None:
        if len(led_state) != self.num_leds:
            raise ValueError(f"Invalid LED state. Must be a list of length {self.num_leds}.")

    def _validate_led_idx(self, led_idx: int) -> None:
        if led_idx < 0 or led_idx >= self.num_leds:
            raise ValueError(f"LED index {led_idx} is out of bounds.")

    def _send_state(self) -> None:
        for chunk_idx in range(self.num_chunks):

            # Send one data chunk
            led_idx_offset = chunk_idx * self.leds_per_chunk
            bytes_to_send = []
            for led_idx in range(self.leds_per_chunk):
                bytes_to_send.append(self.state[led_idx + led_idx_offset].to_bytes())
            self.ser.write(b"".join(bytes_to_send))

            # Wait for ack
            self._wait_for_ack()

    def _wait_for_ack(self, num_tries: int = 5) -> None:
        for i in range(num_tries):
            # Read a line from the serial buffer
            line_bytes = self.ser.readline()
            line_str = line_bytes.decode("utf-8")
            line_str = line_str[:-1]  # Remove \n at the end
            if line_str == self.ack_msg:
                return
            else:
                print(f"Invalid ack message received. Got {line_str}, expected {self.ack_msg}.")
                if i < num_tries - 1:
                    print("Trying again.")
        raise TimeoutError(f"Failed to receive ack after {num_tries} tries.")

    def set_single_led(self, led_idx: int, hsv: HSV) -> None:
        self._validate_led_idx(led_idx)
        self.state[led_idx] = hsv
        self._send_state()

    def set_all_leds(self, led_state: list[HSV]) -> None:
        self._validate_led_state(led_state)
        self.state = led_state
        self._send_state()


def test_color_cycle():
    PORT = "COM11"
    BAUDRATE = 1000000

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

if __name__ == "__main__":
    test_color_cycle()
