from framebuf import FrameBuffer, RGB565, GS4_HMSB
from components.st7735 import TFT, TFTColor
from ui.sysfont import sysfont

class UIFrameBuffer:
    def __init__(self):
        self.buf = bytearray(160*128*2)
        self.framebuf = FrameBuffer(self.buf, 160, 128, RGB565)
        self.frame_width = 160
        self.frame_height = 128

        self.color_map = {
            "black": TFT.BLACK,
            "white": TFT.WHITE,
            "gray": TFT.GRAY,
            "darkgray": TFTColor(38, 38, 38),
            "accent": TFTColor(42, 130, 218)
        }


    def fill(self, color):
        color = self.color_map[color]

        hi = color >> 8
        lo = color & 0xFF

        # write in chunks for speed
        pair = bytes((hi, lo)) * 32
        ln = len(self.buf)

        i = 0
        while i + 64 <= ln:
            self.buf[i:i+64] = pair
            i += 64

        # tail
        while i < ln:
            self.buf[i]   = hi
            self.buf[i+1] = lo
            i += 2

    def tint_darken(self, divisor=4):
        # insanely slow
        # only use sparingly
        buf = self.buf
        ln = len(buf)

        for i in range(0, ln, 2):
            color = (buf[i] << 8) | buf[i+1]

            r = (color >> 11) & 0x1F
            g = (color >> 5)  & 0x3F
            b = color & 0x1F

            r //= divisor
            g //= divisor
            b //= divisor

            new = (r << 11) | (g << 5) | b
            buf[i]   = new >> 8
            buf[i+1] = new & 0xFF

    def _put_pixel(self, x, y, color):
        i = (y * self.frame_width + x) * 2
        self.buf[i]   = color >> 8
        self.buf[i+1] = color & 0xFF

    def draw_image(self, path, x, y, w, h):
        with open("resources/" + path, "rb") as f:
            img = f.read()

        src = memoryview(img)
        dst = self.buf

        for row in range(h):
            src_start = row * w * 2
            dst_start = ((y + row) * self.frame_width + x) * 2
            dst[dst_start:dst_start + w * 2] = src[src_start:src_start + w * 2]

    def draw_horizontal_line(self, x, y, width, color):
        color = self.color_map[color]
        self.framebuf.hline(x, y, int(width), (color >> 8) | ((color & 0xff) << 8))

    def draw_rect(self, x, y, w, h, color):
        color = self.color_map[color]
        self.framebuf.rect(x, y, w, h, (color >> 8) | ((color & 0xff) << 8), True)

    def draw_char(self, x, y, ch, color, font, size=(1,1), bg=None):
        if font is None:
            return

        start = font["Start"]
        end   = font["End"]
        ci = ord(ch)

        if not (start <= ci <= end):
            return

        fw = font["Width"]
        fh = font["Height"]

        ci = (ci - start) * fw
        glyph = font["Data"][ci:ci + fw]

        sx, sy = size

        for col in range(fw):
            bits = glyph[col]
            for row in range(fh):
                px = x + col * sx
                py = y + row * sy

                draw_fg = bits & 0x01
                bits >>= 1

                for dx in range(sx):
                    for dy in range(sy):
                        tx = px + dx
                        ty = py + dy
                        if not (0 <= tx < self.frame_width and 0 <= ty < self.frame_height):
                            continue

                        if draw_fg:
                            self._put_pixel(tx, ty, color)
                        elif bg is not None:
                            self._put_pixel(tx, ty, bg)

    def draw_text(self, text, x, y, color, bg=None, font=sysfont, size=1, nowrap=False):
        color = self.color_map[color]
        bg = self.color_map[bg]

        if size is None:
            size = 1

        if isinstance(size, (int, float)):
            sx = sy = int(size)
        else:
            sx, sy = size

        cx = x
        cy = y
        step = sx * font["Width"] + 1

        for ch in text:
            self.draw_char(cx, cy, ch, color, font, (sx, sy), bg)
            cx += step

            if cx + step > self.frame_width:
                if nowrap:
                    break
                cx = x
                cy += font["Height"] * sy + 1
