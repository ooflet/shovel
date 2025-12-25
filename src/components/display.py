from machine import Pin, PWM, SPI
from components.st7735 import TFT, TFTColor
from ui.sysfont import sysfont

class Display:
    def __init__(self, sck_pin=18, mosi_pin=19, miso_pin=16, cs_pin=20, dc_pin=22, reset_pin=26, width=128, height=160):
        self.spi = SPI(0, baudrate=30000000,  polarity=0, phase=0, sck=Pin(sck_pin), mosi=Pin(mosi_pin), miso=Pin(miso_pin))
        
        self.color_map = {
            "black": TFT.BLACK,
            "white": TFT.WHITE,
            "gray": TFT.GRAY,
            "darkgray": TFTColor(38, 38, 38),
            "accent": TFTColor(42, 130, 218)
        }

        self.backlight = PWM(Pin(17))
        self.backlight.freq(1000)      # 1 kHz is typical for backlights
        
        self.set_brightness(0)
        
        self.cs = Pin(cs_pin, Pin.OUT)
        self.dc = Pin(dc_pin, Pin.OUT)
        self.reset = Pin(reset_pin, Pin.OUT)
        
        self.tft = TFT(self.spi, self.dc, self.reset, self.cs)
        self.tft.initr() # red tab model
        self.tft.rgb(True)
        self.tft.rotation(1)
        self.tft.fill(TFT.WHITE)


        self.verbose_enabled = False
        self.print_vertical_pos = 1
        
    def set_brightness(self, brightness):
        self.backlight.duty_u16(int(65535 * brightness))

    def draw_image(self, path, x, y, w, h):
        with open("resources/"+path, "rb") as f:
            buf = f.read()
        self.tft._setwindowloc((x, y), (x + w - 1, y + h - 1))
        self.tft._writedata(buf)

    def fill(self, color):
        self.tft.fill(self.color_map[color])

    def enable_verbose(self):
        print("Verbose Enabled")
        #self.draw_image("verbose.bin", 0, 0, 160, 128)
        self.verbose_enabled = True

    def draw_rect(self, x, y, w, h, color):
        self.tft.fillrect((x, y), (w, h), self.color_map[color])

    def draw_text(self, text, x, y, color, bgcolor="black", size=1, nowrap=False):
        if size is None:
            size = 1
            
        self.tft.text((x, y), text, self.color_map[color], sysfont, size, self.color_map[bgcolor], nowrap)

    def draw_horizontal_line(self, x, y, width, color):
        color = self.color_map[color]
        self.tft.hline((x, y), int(width), color)

    def print(self, text, nowrap=False):
        self.tft.text((1, self.print_vertical_pos), text, TFT.BLACK, sysfont, 1, TFT.WHITE, nowrap=nowrap)
        self.print_vertical_pos += 8
        if self.print_vertical_pos > 128:
            self.tft.fill(TFT.WHITE)
            self.print_vertical_pos = 1
        
    def print_verbose(self, text):
        if not self.verbose_enabled:
            return

        self.print(text)
        

