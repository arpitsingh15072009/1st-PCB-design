
# Desk Companion

A MicroPython desktop companion, centered around the **Raspberry Pi Pico H**, an **ST7789V TFT display**, and an **AHT20 temperature and humidity sensor**.

This is a simple desk display with a clock, a calendar, indoor environment measurements, and a pixel portrait.

> **Development status:** Firmware sources are written, but hardware has not yet been assembled for testing. Page orientation, sensor values, RAM usage, and button/encoder operation to be confirmed on hardware.

### Features

The interface contains five pages:

1. **Home** - Digital clock, date, pixel portrait, temperature and humidity.
2. **Indoor** - Temperature and humidity values from the AHT20 sensor.
3. **Calendar** - A monthly calendar with the current day highlighted.
4. **Weather** - A note that live outdoor weather data is not available.
5. **About** - Lists the main hardware used and project details.

### Hardware

- Raspberry Pi Pico H (RP2040)
- ST7789V 240 × 320 SPI TFT display
- AHT20 temperature and humidity sensor
- Rotary encoder with push switch
- Additional push button
- Personal RGB565 pixel portrait

### Pin connections

### TFT display

| Display signal | Pico GPIO |
|---|---:|
| SCK | GP18 |
| MOSI | GP19 |
| CS | GP17 |
| DC | GP20 |
| RST | GP21 |
| Backlight | GP22 |

### AHT20 sensor

| Sensor signal | Pico GPIO |
|---|---:|
| SDA | GP4 |
| SCL | GP5 |

### Rotary encoder and button

| Component signal | Pico GPIO |
|---|---:|
| Encoder A | GP13 |
| Encoder B | GP14 |
| Encoder switch | GP12 |
| Additional push button | GP11 |

Wiring is via the power and ground pins for each component. Check your display and sensor module breakout boards to determine their power requirements before applying power.

### Controls

- Rotate the encoder to move between pages.
- Press the encoder push button to go to the next page.
- Press the additional push button to go to the next page.

### Firmware

The project uses **MicroPython**, not Arduino C++.

Required files on the Raspberry Pi Pico:

```text
main.py
st7789.py
my_pixel_portrait.rgb565
```

- `main.py` - Main program, display interface, clock, calendar, sensor, and button/encoder handling.
- `st7789.py` - SPI TFT display driver.
- `my_pixel_portrait.rgb565` - RGB565 pixel portrait, used on the Home page.

The pixel portrait is expected to be **96 × 128 pixels** in size with a file size of **24,576 bytes**.

### Getting started

1. Flash the Raspberry Pi Pico H with MicroPython by choosing the matching RP2040 firmware from the [MicroPython download page](https://micropython.org/download/RPI_PICO/).
2. In Thonny choose the Raspberry Pi Pico as the interpreter.
3. Connect the Pico to your computer.
4. Copy `main.py`, `st7789.py` and `my_pixel_portrait.rgb565` to the RPi Pico.
5. Make sure the application is saved on the Pico as `main.py`.
6. Restart the board to run the application.

### Clock configuration

The clock uses the Pico's internal RTC.

The initial date and time is set in the following lines near the start of `main.py`:

```python
START_YEAR = 2026
START_MONTH = 12
START_DAY = 12
START_HOUR = 0
START_MINUTE = 0
START_SECOND = 0
```

Modify them to the desired initial date and time.

**Note:** The firmware in place will initialise the RTC from these constants on each start up. Note that the Pico H doesn't have a battery-backed real-time clock in this project, so you'll have to re-set the time after a restart or power-loss.

### Weather limitation

The Raspberry Pi Pico H does not have built-in wi-fi capabilities.

The Weather page is therefore for information only and will not provide a live update of the outdoor weather forecast. Indoor temperature and humidity data is available from the AHT20 sensor on the Indoor page.

### Technical notes

- The AHT20 is accessed via I²C at address 0x38.
- The sensor is polled every three seconds, roughly.
- The display is SPI-based, with an RGB565 framebuffer.
- The current firmware uses a framebuffer the size of the full display. The available memory on the RP2040 should be confirmed on the hardware.


### Schematic
<img width="1295" alt="Schematic" src="https://github.com/user-attachments/assets/e2650237-2c08-4e3d-bd1b-0b48050dd26c" />

### PCB layout
<img width="707" height="647" alt="image" src="https://github.com/user-attachments/assets/4c60c200-dbd9-4426-ab9e-2641cbc021b6" />

### 3D view
<img width="925" height="723" alt="image" src="https://github.com/user-attachments/assets/da388170-6c48-4933-adb9-9d07316d7078" />


### Project status


| Area | Status |
|---|---|
| MicroPython application source | Prepared |
| ST7789 display driver | Prepared |
| AHT20 sensor code | Prepared |
| Pixel portrait asset | Prepared |
| KiCad project files | Included separately |
| Physical hardware testing | Pending |

This is a Work in Progress. Check hardware compatibility and runtime status on real hardware before declaring this project complete.
