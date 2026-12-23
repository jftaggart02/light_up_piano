# light_up_piano

A repository of code for the light-up piano project: adding LED lights to a piano that react to pressed keys.

## Hardware Setup

If you have one of those old electric keyboards with a MIDI IN and a MIDI OUT, you need to buy a cable that goes from MIDI to USB. Plug the cable labelled "MIDI IN" to the port on the piano named "MIDI OUT" and vice versa.

## Installation: Computer

```
git clone https://github.com/jftaggart02/light_up_piano.git
cd light_up_piano
python -m venv venv
. ./venv/Scripts/activate
pip install -r requirements.txt
```
