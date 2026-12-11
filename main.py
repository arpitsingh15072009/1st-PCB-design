
"""
DESK COMPANION
Raspberry Pi Pico H + ST7789V + AHT20
MicroPython firmware

Pages:
1. Home
2. Indoor
3. Calendar
4. Weather
5. About

Hardware:
TFT: SCK GP18, MOSI GP19, CS GP17, DC GP20,
     RST GP21, BL GP22
AHT20: SDA GP4, SCL GP5
Encoder: A GP13, B GP14, switch GP12
Button: GP11

Required files on Pico:
- main.py
- st7789.py
- my_pixel_portrait.rgb565
"""

from machine import Pin, SPI, I2C, RTC
import time
import framebuf
import st7789




DISPLAY_WIDTH = 240
DISPLAY_HEIGHT = 320

TFT_SCK = 18
TFT_MOSI = 19
TFT_CS = 17
TFT_DC = 20
TFT_RST = 21
TFT_BL = 22

AHT_SDA = 4
AHT_SCL = 5

ENC_A = 13
ENC_B = 14
ENC_SW = 12
PUSH_BUTTON = 11

BACKLIGHT_ACTIVE_HIGH = True


START_YEAR = 2026
START_MONTH = 12
START_DAY = 12
START_HOUR = 0
START_MINUTE = 0
START_SECOND = 0


PORTRAIT_WIDTH = 96
PORTRAIT_HEIGHT = 128



def weekday_sunday_zero(year, month, day):
    """Return weekday: Sunday=0, Monday=1 ... Saturday=6."""

    offsets = [0, 3, 2, 5, 0, 3,
               5, 1, 4, 6, 2, 4]

    y = year

    if month < 3:
        y -= 1

    result = (
        y + y // 4 - y // 100 + y // 400
        + offsets[month - 1] + day
    ) % 7

    return result


def days_in_month(year, month):

    month_lengths = [
        31, 28, 31, 30, 31, 30,
        31, 31, 30, 31, 30, 31
    ]

    if month == 2:
        leap = (
            year % 4 == 0 and
            (year % 100 != 0 or year % 400 == 0)
        )

        return 29 if leap else 28

    return month_lengths[month - 1]


MONTH_NAMES = [
    "January", "February", "March",
    "April", "May", "June",
    "July", "August", "September",
    "October", "November", "December"
]

DAY_NAMES = ["Su", "Mo", "Tu", "We", "Th", "Fr", "Sa"]



rtc = RTC()


def initialise_clock():

    weekday = weekday_sunday_zero(
        START_YEAR, START_MONTH, START_DAY
    )

    
    rtc_weekday = (weekday + 6) % 7

    rtc.datetime((
        START_YEAR,
        START_MONTH,
        START_DAY,
        rtc_weekday,
        START_HOUR,
        START_MINUTE,
        START_SECOND,
        0
    ))


initialise_clock()


def get_datetime():
    return rtc.datetime()




class AHT20:

    ADDRESS = 0x38

    def __init__(self, i2c):

        self.i2c = i2c

        time.sleep_ms(40)

        devices = self.i2c.scan()

        if self.ADDRESS not in devices:
            raise OSError("AHT20 not detected")

        status = self.i2c.readfrom(self.ADDRESS, 1)[0]

        
        if not (status & 0x08):
            self.i2c.writeto(
                self.ADDRESS,
                bytes([0xBE, 0x08, 0x00])
            )
            time.sleep_ms(10)

    def read(self):

        
        self.i2c.writeto(
            self.ADDRESS,
            bytes([0xAC, 0x33, 0x00])
        )

        time.sleep_ms(85)

        data = self.i2c.readfrom(self.ADDRESS, 6)

        if len(data) != 6:
            raise OSError("Invalid sensor response")

        if data[0] & 0x80:
            raise OSError("Sensor is busy")

        raw_humidity = (
            (data[1] << 12) |
            (data[2] << 4) |
            (data[3] >> 4)
        )

        raw_temperature = (
            ((data[3] & 0x0F) << 16) |
            (data[4] << 8) |
            data[5]
        )

        humidity = (
            raw_humidity * 100.0 / 1048576.0
        )

        temperature = (
            raw_temperature * 200.0 / 1048576.0
            - 50.0
        )

        return temperature, humidity



spi = SPI(
    0,
    baudrate=20_000_000,
    polarity=0,
    phase=0,
    sck=Pin(TFT_SCK),
    mosi=Pin(TFT_MOSI),
    miso=None
)

display = st7789.ST7789(
    spi,
    DISPLAY_WIDTH,
    DISPLAY_HEIGHT,
    reset=Pin(TFT_RST, Pin.OUT),
    dc=Pin(TFT_DC, Pin.OUT),
    cs=Pin(TFT_CS, Pin.OUT),
    rotation=0
)

backlight = Pin(TFT_BL, Pin.OUT)

backlight.value(
    1 if BACKLIGHT_ACTIVE_HIGH else 0
)

i2c = I2C(
    0,
    sda=Pin(AHT_SDA),
    scl=Pin(AHT_SCL),
    freq=100_000
)

encoder_a = Pin(ENC_A, Pin.IN, Pin.PULL_UP)
encoder_b = Pin(ENC_B, Pin.IN, Pin.PULL_UP)

encoder_switch = Pin(
    ENC_SW, Pin.IN, Pin.PULL_UP
)

push_button = Pin(
    PUSH_BUTTON, Pin.IN, Pin.PULL_UP
)



sensor = None
sensor_error = None

temperature = None
humidity = None

try:
    sensor = AHT20(i2c)

except Exception as error:
    sensor_error = str(error)




BLACK = st7789.BLACK
WHITE = st7789.WHITE
RED = st7789.RED
GREEN = st7789.GREEN
CYAN = st7789.CYAN
YELLOW = st7789.YELLOW

DARK = st7789.color565(18, 28, 48)
PANEL = st7789.color565(30, 44, 68)
GREY = st7789.color565(160, 175, 190)

pages = [
    "Home",
    "Indoor",
    "Calendar",
    "Weather",
    "About"
]

page_index = 0




def write_text(text, x, y, colour=WHITE):

    display.fb.text(
        str(text),
        x,
        y,
        colour
    )


def draw_header(title):

    display.fb.fill(DARK)

    write_text("DESK COMPANION", 12, 10, CYAN)

    display.fb.hline(
        12, 29, DISPLAY_WIDTH - 24, CYAN
    )

    write_text(title.upper(), 12, 42, YELLOW)


def draw_footer():

    display.fb.hline(
        12,
        294,
        DISPLAY_WIDTH - 24,
        CYAN
    )

    write_text(
        "ROTATE: PAGE  PRESS: NEXT",
        12,
        304,
        GREY
    )


def finish_screen():

    draw_footer()

    
    display._push_buffer()



def draw_home():

    dt = get_datetime()

    year, month, day = dt[0], dt[1], dt[2]
    hour, minute, second = dt[4], dt[5], dt[6]

    draw_header("Home")

    
    clock_text = "{:02d}:{:02d}:{:02d}".format(
        hour, minute, second
    )

    write_text(clock_text, 72, 59, WHITE)

    
    date_text = "{:02d} {} {}".format(
        day,
        MONTH_NAMES[month - 1][:3],
        year
    )

    write_text(date_text, 80, 75, CYAN)

   
    try:

        with open(
            "my_pixel_portrait.rgb565", "rb"
        ) as image_file:

            portrait_data = image_file.read()

        expected_size = (
            PORTRAIT_WIDTH * PORTRAIT_HEIGHT * 2
        )

        if len(portrait_data) != expected_size:
            raise ValueError("Portrait file size is incorrect")

        portrait_fb = framebuf.FrameBuffer(
            portrait_data,
            PORTRAIT_WIDTH,
            PORTRAIT_HEIGHT,
            framebuf.RGB565
        )

        display.fb.blit(
            portrait_fb,
            72,
            94
        )

    except Exception:
        write_text(
            "Portrait unavailable",
            48,
            145,
            RED
        )

    write_text("HEY! THAT'S ME :)", 56, 230, YELLOW)

   
    if temperature is not None:

        write_text(
            "{:.1f} C".format(temperature),
            35, 254, GREEN
        )

    else:

        write_text(
            "Temp: --",
            35, 254, GREY
        )

    if humidity is not None:

        write_text(
            "{:.0f}% HUMIDITY".format(humidity),
            125, 254, CYAN
        )

    else:

        write_text(
            "Humidity: --",
            125, 254, GREY
        )

    finish_screen()



def draw_indoor():

    draw_header("Indoor Environment")

    write_text("AHT20 SENSOR", 65, 83, CYAN)

    display.fb.rect(
        15, 110, 210, 65, CYAN
    )

    write_text("TEMPERATURE", 27, 124, WHITE)

    if temperature is not None:

        write_text(
            "{:.1f} C".format(temperature),
            27, 148, GREEN
        )

    else:

        write_text(
            "No reading",
            27, 148, RED
        )

    display.fb.rect(
        15, 190, 210, 65, CYAN
    )

    write_text("HUMIDITY", 27, 204, WHITE)

    if humidity is not None:

        write_text(
            "{:.1f} %".format(humidity),
            27, 228, GREEN
        )

    else:

        write_text(
            "No reading",
            27, 228, RED
        )

    if sensor_error is not None:

        write_text(
            "Check AHT20 wiring",
            27, 270, RED
        )

    finish_screen()




def draw_calendar():

    dt = get_datetime()

    year = dt[0]
    month = dt[1]
    today = dt[2]

    draw_header("Calendar")

    write_text(
        "{} {}".format(
            MONTH_NAMES[month - 1],
            year
        ),
        55, 76, WHITE
    )

    
    cell_width = 32
    start_x = 8

    for index in range(7):

        write_text(
            DAY_NAMES[index],
            start_x + index * cell_width,
            105,
            CYAN
        )

    first_weekday = weekday_sunday_zero(
        year, month, 1
    )

    total_days = days_in_month(year, month)

    for day_number in range(1, total_days + 1):

        position = first_weekday + day_number - 1

        column = position % 7
        row = position // 7

        x = start_x + column * cell_width
        y = 135 + row * 23

        
        if day_number == today:

            display.fb.fill_rect(
                x - 2,
                y - 2,
                22,
                19,
                CYAN
            )

            write_text(
                day_number,
                x,
                y,
                BLACK
            )

        else:

            write_text(
                day_number,
                x,
                y,
                WHITE
            )

    write_text(
        "Today's date is highlighted",
        20, 280, YELLOW
    )

    finish_screen()



def draw_weather():

    draw_header("Weather")

    write_text(
        "OUTDOOR WEATHER",
        38, 95, CYAN
    )

    write_text(
        "Not connected",
        58, 135, RED
    )

    write_text(
        "Pico H has no Wi-Fi.",
        28, 180, WHITE
    )

    write_text(
        "Live forecast unavailable.",
        15, 202, WHITE
    )

    write_text(
        "Indoor readings are on",
        30, 240, GREEN
    )

    write_text(
        "the Indoor page.",
        58, 255, GREEN
    )

    finish_screen()




def draw_about():

    draw_header("About")

    write_text(
        "DESK COMPANION",
        45, 83, CYAN
    )

    write_text(
        "Raspberry Pi Pico H",
        35, 120, WHITE
    )

    write_text(
        "ST7789V Display",
        35, 145, WHITE
    )

    write_text(
        "AHT20 Sensor",
        35, 170, WHITE
    )

    write_text(
        "Rotary Encoder",
        35, 195, WHITE
    )

    write_text(
        "Clock + Calendar",
        35, 220, GREEN
    )

    write_text(
        "Personal Pixel Portrait",
        25, 245, YELLOW
    )

    finish_screen()






def draw_current_page():

    if page_index == 0:
        draw_home()

    elif page_index == 1:
        draw_indoor()

    elif page_index == 2:
        draw_calendar()

    elif page_index == 3:
        draw_weather()

    elif page_index == 4:
        draw_about()


def next_page():

    global page_index

    page_index = (
        page_index + 1
    ) % len(pages)

    draw_current_page()


def previous_page():

    global page_index

    page_index = (
        page_index - 1
    ) % len(pages)

    draw_current_page()






last_encoder_a = encoder_a.value()

last_button_state = push_button.value()
last_switch_state = encoder_switch.value()

last_sensor_read = time.ticks_ms() - 3000
last_draw_second = -1

last_interaction = time.ticks_ms()

draw_current_page()


while True:

    now = time.ticks_ms()

   
    
    

    if time.ticks_diff(
        now, last_sensor_read
    ) >= 3000:

        last_sensor_read = now

        if sensor is not None:

            try:

                temperature, humidity = sensor.read()
                sensor_error = None

            except Exception as error:

                sensor_error = str(error)

        
        draw_current_page()

    
    
   

    current_a = encoder_a.value()

    if current_a != last_encoder_a:

        if current_a == 0:

            if time.ticks_diff(
                now, last_interaction
            ) > 150:

                if encoder_b.value() != current_a:
                    next_page()

                else:
                    previous_page()

                last_interaction = now

        last_encoder_a = current_a

    
   
    

    button_state = push_button.value()

    if (
        button_state == 0
        and last_button_state == 1
        and time.ticks_diff(now, last_interaction) > 150
    ):

        next_page()
        last_interaction = now

    last_button_state = button_state

    
    
    

    switch_state = encoder_switch.value()

    if (
        switch_state == 0
        and last_switch_state == 1
        and time.ticks_diff(now, last_interaction) > 150
    ):

        next_page()
        last_interaction = now

    last_switch_state = switch_state

    
    
    

    dt = get_datetime()
    current_second = dt[6]

    if current_second != last_draw_second:

        last_draw_second = current_second

        if page_index == 0 or page_index == 2:
            draw_current_page()

    time.sleep_ms(10)
    
    
