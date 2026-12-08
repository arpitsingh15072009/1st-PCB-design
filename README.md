# Desk Weather Display

A small desk gadget built around a Raspberry Pi Pico. A 2.0" colour TFT shows live
temperature and humidity from an AHT20 sensor. A rotary encoder flips between pages,
and a button switches between degrees C and F. Designed for Hack Club Half-Life
(Displays theme).

## Features
- Page 1: current temperature and humidity
- Page 2: temperature graph for the last 2 minutes
- Page 3: minimum and maximum since last reset
- Encoder turn = change page, encoder press = reset min/max, button = C / F

## Hardware
| Part | Notes |
|---|---|
| Raspberry Pi Pico | main board, soldered into the PCB |
| 2.0" ST7789 240x320 SPI TFT | plugs into the 8-pin socket J1 |
| AHT20 breakout | plugs into the 4-pin socket J2 |
| EC11 rotary encoder, tactile button | user input |

Full parts list with prices: [BOM.csv](BOM.csv).

## Pinout
| Signal | Pico pin |
|---|---|
| TFT SCK / MOSI | GP18 / GP19 (SPI0) |
| TFT CS / DC / RST / BL | GP17 / GP20 / GP21 / GP22 |
| AHT20 SDA / SCL | GP4 / GP5 (I2C0) |
| Button | GP12 |
| Encoder switch / A / B | GP13 / GP14 / GP15 |
## Design files
- `TFT_Display_Project.kicad_sch` - schematic
- `TFT_Display_Project.kicad_pcb` - PCB (F.Cu signals, GND fill on B.Cu)

### Schematic
<img width="1295" alt="Schematic" src="https://github.com/user-attachments/assets/e2650237-2c08-4e3d-bd1b-0b48050dd26c" />

### PCB layout
<img width="707" height="647" alt="image" src="https://github.com/user-attachments/assets/4c60c200-dbd9-4426-ab9e-2641cbc021b6" />



### 3D view
<img width="925" height="723" alt="image" src="https://github.com/user-attachments/assets/da388170-6c48-4933-adb9-9d07316d7078" />


## Firmware
`firmware/firmware.ino` (Arduino). Install the "Raspberry Pi Pico/RP2040" core by
Earle Philhower, plus the libraries Adafruit GFX, Adafruit ST7735 and ST7789, and
Adafruit AHTX0. Select the board "Raspberry Pi Pico" and upload.

## Notes
- The display socket J1 pin order must match your exact TFT module. Check the module's
  listing before ordering and edit the J1 net labels if it differs.
- If your TFT has no backlight transistor, add the P-MOSFET circuit and set
  `BL_INVERTED 1` in the firmware.

## Build status
Design stage. Parts are ordered after the design is approved.
