
"""
ST7789 SPI display driver for Raspberry Pi Pico.
240x320 RGB565 framebuffer.
"""

import time
import framebuf


def color565(r, g, b):
    return ((r & 0xF8) << 8) | ((g & 0xFC) << 3) | (b >> 3)


BLACK = color565(0, 0, 0)
WHITE = color565(255, 255, 255)
RED = color565(255, 0, 0)
GREEN = color565(0, 255, 0)
BLUE = color565(0, 0, 255)
CYAN = color565(0, 255, 255)
YELLOW = color565(255, 255, 0)


class ST7789:

    SWRESET = 0x01
    SLPOUT = 0x11
    NORON = 0x13
    INVON = 0x21
    DISPON = 0x29
    CASET = 0x2A
    RASET = 0x2B
    RAMWR = 0x2C
    MADCTL = 0x36
    COLMOD = 0x3A

    def __init__(self, spi, width, height,
                 reset, dc, cs, rotation=0):

        self.spi = spi
        self.width = width
        self.height = height

        self.reset_pin = reset
        self.dc = dc
        self.cs = cs
        self.rotation = rotation

        self.buffer = bytearray(width * height * 2)

        self.fb = framebuf.FrameBuffer(
            self.buffer,
            width,
            height,
            framebuf.RGB565
        )

        self.cs.value(1)
        self.dc.value(0)

        self._reset()
        self._init()
        self.fill(BLACK)

    def _write(self, command=None, data=None):

        self.cs.value(0)

        if command is not None:
            self.dc.value(0)
            self.spi.write(bytes([command]))

        if data is not None:
            self.dc.value(1)
            self.spi.write(data)

        self.cs.value(1)

    def _reset(self):

        self.reset_pin.value(1)
        time.sleep_ms(50)

        self.reset_pin.value(0)
        time.sleep_ms(50)

        self.reset_pin.value(1)
        time.sleep_ms(150)

    def _init(self):

        self._write(self.SWRESET)
        time.sleep_ms(150)

        self._write(self.SLPOUT)
        time.sleep_ms(120)

        
        self._write(self.COLMOD, b"\x55")
        time.sleep_ms(10)

        
        self._write(self.MADCTL, b"\x00")

        self._write(self.INVON)
        self._write(self.NORON)

        time.sleep_ms(10)

        self._write(self.DISPON)
        time.sleep_ms(100)

    def _set_window(self, x0, y0, x1, y1):

        
        self._write(
            self.CASET,
            bytes([
                (x0 >> 8) & 0xFF,
                x0 & 0xFF,
                (x1 >> 8) & 0xFF,
                x1 & 0xFF
            ])
        )

        self._write(
            self.RASET,
            bytes([
                (y0 >> 8) & 0xFF,
                y0 & 0xFF,
                (y1 >> 8) & 0xFF,
                y1 & 0xFF
            ])
        )

        self._write(self.RAMWR)

    def fill(self, colour):

        
        self.fb.fill(colour)
        self._push_buffer()

    def text(self, string, x, y, colour=WHITE):

        self.fb.text(str(string), x, y, colour)
        self._push_buffer()

    def hline(self, x, y, width, colour):

        self.fb.hline(x, y, width, colour)
        self._push_buffer()

    def _push_buffer(self):

        self._set_window(
            0, 0,
            self.width - 1,
            self.height - 1
        )

        self.cs.value(0)
        self.dc.value(1)

        self.spi.write(self.buffer)

        self.cs.value(1)
