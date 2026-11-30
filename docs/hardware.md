# Hardware

Fritzing sketch: [fritzing/Smart_Plant_Monitor_Pi5.fzz](fritzing/Smart_Plant_Monitor_Pi5.fzz)
(breadboard view: [PNG](fritzing/Smart_Plant_Monitor_Pi5_breadboard.png),
schematic view: [PNG](fritzing/Smart_Plant_Monitor_Pi5_schematic.png)).

![Breadboard view](fritzing/Smart_Plant_Monitor_Pi5_breadboard.png)

## Components

| Component | Qty | Purpose |
|---|---|---|
| Raspberry Pi 5 and official 27 W power supply | 1 | Main controller |
| microSD card, 32 GB | 1 | Raspberry Pi OS |
| Capacitive soil moisture sensor v1.2 | 1 | Soil Dry / Wet |
| DHT22 (AM2302) temperature and humidity sensor | 1 | Air temperature and humidity |
| Phototransistor | 1 | Light / Dark |
| Red LED | 1 | Comes on when the soil is dry |
| 220 Ω resistor | 1 | Limits the LED current |
| 10 kΩ resistor | 2 | DHT22 pull-up, phototransistor pull-down |
| Full-size breadboard, jumper wires (male-male and female-male) | - | Building the prototype |

There is no pump and no ADC. The Pi 5 has no analogue inputs, so the soil
sensor and the phototransistor are read as digital HIGH/LOW levels.

## Wiring

Pin numbers are the physical pins on the Pi's 40-pin header.
Everything runs from 3.3 V, so no GPIO pin ever sees more than 3.3 V.

### Power rails

| Pi pin | Breadboard |
|---|---|
| Pin 1 (3V3) | Bottom + rail |
| Pin 6 (GND) | Bottom − rail |

### Soil moisture sensor (jumper wires straight to the Pi)

| Sensor pin | Pi pin |
|---|---|
| VCC | Pin 17 (3V3) |
| GND | Pin 9 (GND) |
| AOUT | Pin 15 (GPIO22) |

The sensor gives a higher voltage when the soil is dry. Dry soil reads HIGH
(Dry), wet soil reads LOW (Wet).

### DHT22

| DHT22 pin | Connect to |
|---|---|
| 1 VCC | + rail (3.3 V) |
| 2 DATA | Pi pin 7 (GPIO4), and a 10 kΩ resistor to the + rail (pull-up) |
| 3 | Not connected |
| 4 GND | − rail |

### Phototransistor

| Phototransistor leg | Connect to |
|---|---|
| Collector (C) | + rail (3.3 V) |
| Emitter (E) | Pi pin 13 (GPIO27), and a 10 kΩ resistor to the − rail (pull-down) |

More light lets more current through, so the emitter voltage goes up:
bright = HIGH (Light), dark = LOW (Dark). Which leg is C and which is E
depends on the model, so check its datasheet. If covering it with a hand
doesn't change the reading, turn it round; at 3.3 V with the 10 kΩ resistor
this does no harm.

### Red LED

| From | To |
|---|---|
| Pi pin 11 (GPIO17) | LED anode (longer leg) |
| LED cathode (shorter leg) | 220 Ω resistor, then − rail |

LED current ≈ (3.3 V − 2.0 V) / 220 Ω ≈ 6 mA.

## Before powering on

- Check nothing is connected to a 5 V pin.
- Check the LED's long leg goes to GPIO17.
- Keep water away from the breadboard; only the sensor's prongs go in the soil,
  up to the line on the board.

## First test: soil Dry / Wet

```python
from gpiozero import DigitalInputDevice
from time import sleep

soil = DigitalInputDevice(22, pull_up=None, active_state=True)

while True:
    print("Dry" if soil.value == 1 else "Wet")
    sleep(1)
```

In the air it should print Dry; in a glass of water it should print Wet.
