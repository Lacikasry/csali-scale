# -*- coding: utf-8 -*-
import RPi.GPIO as GPIO
import time

class HX711:
    def __init__(self, dout, pd_sck, gain=128):
        self.PD_SCK = pd_sck
        self.DOUT = dout
        self.GAIN = gain
        GPIO.setwarnings(False)
        GPIO.setmode(GPIO.BCM)
        GPIO.setup(self.PD_SCK, GPIO.OUT)
        GPIO.setup(self.DOUT, GPIO.IN)

    def is_ready(self):
        return GPIO.input(self.DOUT) == 0

    def read(self):
        # Várjuk, amíg a DOUT alacsonyra nem kerül (adat készen)
        while not self.is_ready():
            time.sleep(0.0005)

        data = 0
        for _ in range(24):
            GPIO.output(self.PD_SCK, True)
            data = (data << 1) | GPIO.input(self.DOUT)
            GPIO.output(self.PD_SCK, False)

        # Gain beállító extra pulzus (A:128)
        for _ in range({128:1, 64:3, 32:2}.get(self.GAIN,1)):
            GPIO.output(self.PD_SCK, True)
            GPIO.output(self.PD_SCK, False)

        # Kétkomplementes előjeles konverzió 24 bitre
        if data & 0x800000:
            data |= ~0xFFFFFF
        return data

    def read_average(self, times=5, delay=0.0):
        total = 0
        for _ in range(times):
            total += self.read()
            if delay:
                time.sleep(delay)
        return total / float(times)
