# Plan

## PC: Brain

Responsibilities of the PC:
- Read and parse MIDI input from keyboard
- Decide which LEDs to light up at each timestep, what color, and how bright.

Since MIDI Messages show up on key press and key release, the PC will need to remember which keys are on and which keys are off at any given time.

I'm thinking that the PC runs a script on a timer cadence. In-between timer ticks, the PC is accumulating MIDI messages and updating the "state" of the keyboard (which keys are being pressed and which keys are not). On the timer tick, the PC translates the state of the keyboard into the state of the LEDs and sends it to the arduino.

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

Given key index i from 0 to 87, the following operations will tell you which key and octave:
- Key: i % 12. This returns a value from 0 through 11
- Octave: i // 12. Zero corresponds to the fist octave, etc.

## Arduino Nano: Render PC Output

Responsibilities of the Arduino:
- Translate computer commands (which LED, what color, how bright) into actual LED lighting.

## Serial Interface

How many bytes do we need to send the state of the keyboard (not including the pedal)?
- 88 keys
- Each key:
    - On/off (one byte)
    - Velocity (one byte)
- 176 bytes in total

How many bytes to send the state of the LEDs?
- 144 LEDs
- Each LED:
    - Brightness (one byte)
    - Color (three bytes)
- 576 bytes in total

What is baud rate? Bits per second.
- 9600 baud = 9600 bits per second
- 2,000,000 baud = 2,000,000 bits per second

How many bytes are being sent each second?
- each byte sent is 10 bits: one start bit, eight data bits, and one stop bit
- Example: 2,000,000 baud = 200,000 bytes per second

At 9600 baud, it takes ~1 ms to send one byte. So, it would take ~176 ms (~5.68 Hz) to send the state of the keyboard and ~576 ms (~1.74 Hz) to send the state of the LEDs. Yikes!

The Arduino nano can have a baud rate of up to two million. In that case, it takes 5 microseconds to send one byte. Therefore, it would take ~2.8 ms (~347 Hz) to send the state of the LEDs and ~0.88 ms (~1136 Hz) to send the state of the keyboard.

Since I can send the state of the LEDs really fast, it might be nice to handle as much logic as possible on the PC side in Python and send the state of the LEDs to the arduino.

### Handshake Protocol on Startup

When a computer opens a serial communication with an Arduino (such as Nano or Uno), it triggers the auto-reset of the Arduino. This may take several milliseconds. Therefore, the computer should not immediately send messages and assume the Arduino is ready to receive them. Rather, a simple handshake protocol should be implemented. For example:
1. Computer opens serial communication with Arduino
2. Arduino resets and sends a "READY\n" message when ready.
3. When computer receives the "READY\n" message, it begins sending messages

### How should state of LEDs be sent and received?

Messages cannot be delimited by a newline since we are sending raw data over the serial port. Each byte can be any value between 0 and 127, which can be any ASCII character. Rather, after Arduino sends "ready" signal, it should read, for example, 576 bytes at a time and assume that the computer is sending the proper number of bytes.
