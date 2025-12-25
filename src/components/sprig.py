import json
import os
import time

from machine import Pin, PWM, SPI
from components.sdcard import SDCard
from components.display import Display
from ui.core import UICore

class Sprig:
    def __init__(self):
        self.buttons = {
            "W": Pin(5, Pin.IN, Pin.PULL_UP),
            "A": Pin(6, Pin.IN, Pin.PULL_UP),
            "S": Pin(7, Pin.IN, Pin.PULL_UP),
            "D": Pin(8, Pin.IN, Pin.PULL_UP),
            
            "I": Pin(12, Pin.IN, Pin.PULL_UP),
            "J": Pin(13, Pin.IN, Pin.PULL_UP),
            "K": Pin(14, Pin.IN, Pin.PULL_UP),
            "L": Pin(15, Pin.IN, Pin.PULL_UP), 
            "DEBUG": Pin(25, Pin.IN, Pin.PULL_UP),
        }

        self.display = Display()
        self.power_led = PWM(Pin(28))
        self.power_led.freq(1000)
        self.notification_led = PWM(Pin(4))
        self.notification_led.freq(1000)
        self.ui: UICore = UICore(self)

    def set_spi_mode(self, mode):
        # set the SPI baudrate to the one optimal for the mode
        # if set to display and attempting to read the sd card, it will fail
        # if set to hybrid and attempting to display something to the screen, it will be very slow
        if mode == "display":
            self.display.spi.init(baudrate=15000000, polarity=0, phase=0)
        elif mode == "sd":
            self.sd.init_card(1320000)
        self.display.print_verbose("SPI mode set to "+mode)

    def set_extended_memory_mode(self, enabled):
        if enabled:
            self.ui.draw_to_display()
        else:
            self.ui.draw_to_framebuffer()

    def load_sd(self):
        try:
            # Set up SD Card
            self.sd_spi = SPI(0,baudrate=40000000,sck=Pin(18),mosi=Pin(19),miso=Pin(16))

            # HARD SPI SANITATION
            sd_cs = Pin(21, Pin.OUT, value=1)
            lcd_cs = Pin(17, Pin.OUT, value=1)  # adjust

            time.sleep_ms(5)

            for _ in range(20):
                self.sd_spi.write(b'\xff')

            # Initialize SD card
            self.sd = SDCard(self.sd_spi, Pin(21))
            self.sd.init_card(self.sd.baudrate)
            os.mount(self.sd, "/sd")
            self.display.print_verbose("SD card mounted to /sd")
            return os.listdir("/sd")
        except Exception as e:
            return e
    
    def check_sd(self, directories):
        if isinstance(directories, list):
            # Check if card is formatted
            self.display.print_verbose("SD loaded")
            if "games" not in directories or "config.json" not in directories:
                self.set_spi_mode("display")
                response = self.ui.show_popup("Initialize   card?")

                if response:
                    if self.display.verbose_enabled:
                        self.display.enable_verbose()
                    self.ui.show_progress("Initializing")
                    self.set_spi_mode("sd")
                    for i in range(0, 50, 1):
                        self.ui.update_progress(i, 50)
                        time.sleep(0.001)
                    success = self.init_sd_fs()
                    self.set_spi_mode("display")
                    if success == True:
                        self.ui.show_message("Initialized")
                        return True
                    else:
                        print(success)
                        self.ui.show_message("Failed, view logs for info.")
                        return False
            return True
        else:
            self.display.print_verbose(str(directories))
            if str(directories) is not "no SD card":
                print(directories)
                self.set_spi_mode("display")
                self.ui.show_message("SD card not  supported.")
                return False

    def init_sd_fs(self):
        try:
            directories = os.listdir("/sd")

            if "games" not in directories:
                os.mkdir("/sd/games")
                self.display.print_verbose("Created /sd/games")

            if "config.json" not in directories:
                config = {}
                with open("/sd/config.json", "w+") as f:
                    f.write(json.dumps(config))
                self.display.print_verbose("Created /sd/config.json")
            return True
        except Exception as e:
            return e 

    def turn_on(self):
        self.ui.create_component("splash", "image", {
            "path": "splash.bin",
            "x": 0,
            "y": 0,
            "width": 160,
            "height": 128
        })
        self.ui.update()
        for duty in range(0, 65535, 512):
            self.display.backlight.duty_u16(duty)
            time.sleep(0.0025)

    def fade_led(self, led, state, step=64, delay=0.005, brightness=0.1):
        if state == "on":
            for duty in range(0, int(65535 * brightness), step):
                led.duty_u16(duty)
                time.sleep(delay)

        elif state == "off":
            for duty in range(int(65535 * brightness), -1, -step):
                led.duty_u16(duty)
                time.sleep(delay)

    def get_button(self, bid):
        return not bool(self.buttons[bid].value())