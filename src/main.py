import io
import os
import sys
import time
import machine


from machine import Pin
from components.battery import get_voltage
from components.sprig import Sprig
from apps.launcher import Launcher
from utils.js import JSTranspiler
from utils.ram import RAMMonitor

sprig = Sprig()
ram = RAMMonitor()

def boot():
    sprig.turn_on()

    if sprig.get_button("W"):
        # verbose boot
        sprig.display.enable_verbose()

    if sprig.get_button("I"):
        # verbose boot
        sprig.set_extended_memory_mode(True)

    print(ram.get_usage_string())

    sprig.display.print_verbose("Shovel v0.1b")
    sprig.display.print_verbose(f"Battery at {get_voltage()}v")
    sprig.display.print_verbose("Initialising SD card")
    sprig.load_sd()
    sprig.set_spi_mode("display")
    sprig.display.print_verbose(ram.get_usage_string())
    sprig.display.print_verbose("Running Launcher")
    
    launcher = Launcher(sprig)
    launcher.run()

# try:
boot()
# except Exception as e:
#     buf = io.StringIO()
#     sys.print_exception(e, buf)
#     err_text = buf.getvalue()

#     sprig.set_spi_mode("display")
#     sprig.display.set_brightness(1)
#     sprig.display.fill("black")
#     sprig.display.draw_text("Error occured during boot:"+err_text, 0, 0, "white")