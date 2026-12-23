#include <FastLED.h>

// Constants
#define NUM_LEDS 144
#define LED_PIN 6
#define LED_TYPE WS2812

// Create array of LEDs
CRGB leds[NUM_LEDS];
 
void setup() {
  // Initialize LED strip
  FastLED.addLeds<LED_TYPE, LED_PIN>(leds, NUM_LEDS); 
}

// Loop through the colors
void loop() {

  char brightness = 64;
  char saturation = 255;
  int delay_ms = 10;  // ms

  // Loop through the colors
  for (char color = 0; color < 255; color++) {
    // Set all LEDs to that color
    for (int i = 0; i < NUM_LEDS; i++) {
      leds[i] = CHSV(color, saturation, brightness);
    }
    FastLED.show();
    delay(delay_ms);
  }

}
