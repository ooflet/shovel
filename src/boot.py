import time
from machine import Pin, PWM

power_led = PWM(Pin(28))
power_led.freq(1000)
for duty in range(0, 65535, 512):
    power_led.duty_u16(int(duty * 0.1))
    time.sleep(0.005)