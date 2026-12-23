#include <FastLED.h>

// Constants
#define NUM_LEDS 144
#define LED_PIN 6
#define LED_TYPE WS2812
#define BAUD_RATE 2000000

// Create array of LEDs
CRGB leds[NUM_LEDS];
 
void setup() {
  // Initialize LED strip
  FastLED.addLeds<LED_TYPE, LED_PIN>(leds, NUM_LEDS);

  // Begin serial communication with computer
  Serial.begin(BAUD_RATE);

  // Send a ready signal
  Serial.print("READY\n");
}

void loop() {

  // Get data for all LEDs
  for (int i = 0; i < NUM_LEDS; i++) {

    // Wait until there are at least three bytes available
    while (Serial.available() < 3);

    // Get color
    int hue = Serial.read();

    // Get saturation
    int saturation = Serial.read();

    // Get brightness
    int value = Serial.read();

    // Set the LED HSV value
    leds[i] = CHSV(hue, saturation, value);

  }

  // Update all the LEDs at once
  FastLED.show();

}
