# Reads the plant sensors on the Raspberry Pi 5 and drives the red LED.
#
# Pins (physical pin numbers in docs/hardware.md):
#   soil sensor AOUT  -> GPIO22  HIGH = dry, LOW = wet
#   DHT22 DATA        -> GPIO4   temperature and humidity
#   phototransistor   -> GPIO27  HIGH = light, LOW = dark
#   red LED           -> GPIO17  on when the soil is dry
#
# FakeSensors gives made-up values so the publisher can be tested on a
# laptop with no Pi attached.

import random
import time

SOIL_PIN = 22
DHT_PIN = 4
LIGHT_PIN = 27
LED_PIN = 17
DHT_ATTEMPTS = 3        # the DHT22 often misses a read, so try a few times


class PiSensors:
    def __init__(self):
        # Imported here so the file still loads on a computer without GPIO
        import adafruit_dht
        import board
        from gpiozero import LED, DigitalInputDevice

        self.soil = DigitalInputDevice(SOIL_PIN, pull_up=None, active_state=True)
        self.light = DigitalInputDevice(LIGHT_PIN, pull_up=None, active_state=True)
        self.led = LED(LED_PIN)
        self.dht = adafruit_dht.DHT22(getattr(board, f"D{DHT_PIN}"), use_pulseio=False)

    def soil_dry(self):
        return bool(self.soil.value)

    def is_light(self):
        return bool(self.light.value)

    def temperature_humidity(self):
        # Returns (temperature °C, humidity %), or (None, None) if every try failed
        for _ in range(DHT_ATTEMPTS):
            try:
                temperature, humidity = self.dht.temperature, self.dht.humidity
                if temperature is not None and humidity is not None:
                    return round(temperature, 1), round(humidity, 1)
            except RuntimeError:
                pass            # a missed read: wait and try again
            time.sleep(2)       # the DHT22 needs 2 seconds between reads
        return None, None

    def set_led(self, on):
        self.led.on() if on else self.led.off()

    def close(self):
        self.led.off()
        for part in (self.soil, self.light, self.led):
            part.close()
        self.dht.exit()


class FakeSensors:
    # Same methods as PiSensors, with made-up values
    def __init__(self):
        self.led_state = False

    def soil_dry(self):
        return random.random() < 0.3

    def is_light(self):
        return 7 <= time.localtime().tm_hour < 19

    def temperature_humidity(self):
        return round(random.uniform(18, 24), 1), round(random.uniform(40, 65), 1)

    def set_led(self, on):
        self.led_state = on

    def close(self):
        self.led_state = False
