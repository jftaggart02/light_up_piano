#include <FastLED.h>

// Constants
#define NUM_LEDS 144
#define LED_PIN 6
#define LED_TYPE WS2812
#define BAUD_RATE 2000000  // Bits per second
#define NUM_CHUNKS 9
#define CHUNK_SIZE 48
#define LEDS_PER_CHUNK 16

// Create array of LEDs
CRGB leds[NUM_LEDS];

// Buffer to store received bytes
char buffer[CHUNK_SIZE];

void setup() {
  // Initialize LED strip
  FastLED.addLeds<LED_TYPE, LED_PIN, GRB>(leds, NUM_LEDS);

  // Begin serial communication with computer
  Serial.begin(BAUD_RATE);

  // Send a ready signal
  Serial.print("ACK\n");
}

void loop() {

  // LED state is 432 bytes
  // Arduino buffer size is 64 bytes
  // LED state will be sent in chunks of 48 bytes (9 chunks total)
  // After receiving a chunk, send an acknowledge signal
  for (int chunk = 0; chunk < NUM_CHUNKS; chunk++) {

    // Wait until a chunk of data is ready in the input buffer
    while (Serial.available() < CHUNK_SIZE);

    // Read the chunk
    Serial.readBytes(buffer, CHUNK_SIZE);

    // Compute LED index offset based on the current chunk index
    int led_idx_offset = chunk * LEDS_PER_CHUNK;

    // Loop through the buffer and set the LED values accordingly
    for (int led_idx = 0; led_idx < LEDS_PER_CHUNK; led_idx ++) {

      char hue = buffer[led_idx*3];
      char saturation = buffer[led_idx*3+1];
      char value = buffer[led_idx*3+2];

      leds[led_idx + led_idx_offset] = CHSV(hue, saturation, value);
    }

    // Send an acknowledge signal
    // For last chunk, don't send acknowledge until after FastLED.show()
    if (chunk < NUM_CHUNKS - 1) {
      Serial.print("ACK\n");
    }

  }

  // Reverse the array
  // reverseArray(leds, NUM_LEDS);

  // Update all the LEDs at once
  FastLED.show();

  // Send an acknowledge signal
  Serial.print("ACK\n");

}

void reverseArray(CRGB arr[], int n) {
  int left = 0;
  int right = n - 1;
  while (left < right) {
    CRGB temp = arr[left];
    arr[left] = arr[right];
    arr[right] = temp;
    left++;
    right--;
  }
}

