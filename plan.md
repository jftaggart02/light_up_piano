# Plan

## PC: Brain

Responsibilities of the PC:
- Read and parse MIDI input from keyboard
- Decide which LEDs to light up at each timestep, what color, and how bright.

Since MIDI Messages show up on key press and key release, the PC will need to remember which keys are on and which keys are off at any given time.

I'm thinking that the PC runs a script on a timer cadence. In-between timer ticks, the PC is accumulating MIDI messages and updating the "state" of the keyboard (which keys are being pressed and which keys are not). On the timer tick, the PC sends the state of the keyboard to the arduino.

### MIDI Messages

When piano keys are pressed, a MIDI message of the following format is received:
```python
Message('note_on', note=NOTE, velocity=VELOCITY)
```
where NOTE is a number from 0 to 127 (presumably), and the number maps to keys in the following way:
- Bottom note on keyboard = 21
- Top note on keyboard = 108
Furthermore, VELOCITY is a number from 0 to 127 (presumably). A higher number corresponds to a higher velocity, and 64 is the middle velocity.

When a piano key is released, a MIDI message of the following format is received:
```python
Message('note_off')
```
There are other data in the message, but they are irrelevant.

When the pedal is pressed, the following MIDI message is received:
```python
Message('control_change', control=64, value=127)
```

When the pedal is released, the following MIDI message is received:
```python
Message('control_change', control=64, value=0)
``` 

### Key to LED Mapping

The piano has 88 keys.
- 52 white keys
- 36 black keys

The LED strip has 144 LEDs. They are accessed with indices 0 through 143.

If each white key gets 2 LEDs and each black key gets 1 LED, then there are 4 LEDs left over (two on each end). These could either be on all the time or stay off.

LED indices on edges:
- 0, 1, 142, 143

Assuming piano notes are indexed from 0 to 87, how to map piano note index to LED index?
- Map to a number from 0 to 139 and then add two.

Key indices / LED indices (first octave)
- Each entry will be NOTE: (KEY_INDEX, LED_INDICES)
- A: (0, {0, 1})
- Bb: (1, 2)
- B: (2, {3, 4})
- C: (3, {5, 6})
- Db: (4, 7)
- D: (5, {8, 9})
- Eb: (6, 10)
- E: (7, {11, 12})
- F: (8, {13, 14})
- Gb: (9, 15)
- G: (10, {16, 17})
- Ab: (11, 18)

White keys (first octave):
- A: (0, {0, 1})
- B: (2, {3, 4})
- C: (3, {5, 6})
- D: (5, {8, 9})
- E: (7, {11, 12})
- F: (8, {13, 14})
- G: (10, {16, 17})

Black keys (first octave):
- Bb: (1, 2)
- Db: (4, 7)
- Eb: (6, 10)
- Gb: (9, 15)
- Ab: (11, 18)

Given key index i from 0 to 87, the following operations will tell you which key and octave:
- Key: i % 12. This returns a value from 0 through 11
- Octave: i // 12. Zero corresponds to the fist octave, etc.

A similar pattern can produce an LED index / indices given a key and octave.

## Arduino Nano: Render PC Output

Responsibilities of the Arduino:
- Translate computer commands (which LED, what color, how bright) into actual LED lighting.

I'm thinking the Arduino first waits for a "GO" flag from the PC. Once it receives the GO flag, it runs a mainloop that constantly checks for X Bytes (however long the message needs to be). Once there are X bytes in the buffer, it reads them to determine which LEDs need to be on, how bright, and what color. Then, it lights up the LEDs accordingly.

## Serial Interface

