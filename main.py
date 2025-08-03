from machine import Pin, PWM, SPI
import utime
import random
from st7735.ST7735 import TFT, TFTColor # Библиотека для TFT дисплея
from st7735.sysfont import sysfont as font  # Шрифт для дисплея
from servo import Servo


# Цвета для дисплея
BLACK = TFT.BLACK
WHITE = TFT.WHITE
RED = TFT.RED
GREEN = TFT.GREEN
YELLOW = TFT.CYAN
BLUE = TFT.BLUE
back_color = BLACK
grid_color = TFTColor(161, 209, 174)

# Настройка светодиодов
# 7 светодиодов на антеннах (GPIO 0-6)
antenna_leds = [Pin(i, Pin.OUT) for i in range(7)]
# /*** LED Order for Reference ***/
# GB1 light order - 3, 5, 7, 4, 1, 6, 2
# GB2 light order - 3, 1, 6, 4, 7, 5, 2

def random_shuffle(seq):
    l = len(seq)
    for i in range(l):
        j = random.randrange(l)
        seq[i], seq[j] = seq[j], seq[i]
        
random_shuffle(antenna_leds)

# 3 красных, 1 желтый, 1 зеленый светодиод
red_leds = [Pin(7, Pin.OUT), Pin(8, Pin.OUT), Pin(9, Pin.OUT)]
yellow_led = Pin(10, Pin.OUT)
green_led = Pin(11, Pin.OUT)

# Настройка сервоприводов
servo1 = Servo(Pin(12))
servo2 = Servo(Pin(13))

max_servo_angle=120
time_angle = [(350,0), (300,30), (250,50), (200,70), (150,90), (100,100), (50,120)]

# Настройка пьезодинамика
buzzer = PWM(Pin(14))
buzzer.duty_u16(0)  # Выключить звук

# Настройка кнопок
button1 = Pin(16, Pin.IN, Pin.PULL_UP)
button2 = Pin(17, Pin.IN, Pin.PULL_UP)

# Настройка TFT дисплея 128x128
spi = SPI(0, baudrate=40000000, sck=Pin(18), mosi=Pin(19))

tft = TFT(
    spi,
    aReset=Pin(21, Pin.OUT),
    aCS=Pin(20, Pin.OUT),
    aDC=Pin(22, Pin.OUT)
)
tft.initr()
tft.rotation(2)
tft.rgb(False)
tft.fill(BLACK)

#tft_width = tft.size()[1] - 128
tft_width = 0


#point_radius_1 = [(13, 53), (33,60), (53,70), (73,85), (88,105), (103,125), (115,145)]
point_radius_1 = [(13, 21+tft_width), (33,28+tft_width), (53,38+tft_width), (73,53+tft_width), (88,73+tft_width), (103,93+tft_width), (115,113+tft_width)]
radius = 7
point_radius_2 = [(tft.size()[0]-(radius+10)*i,(radius+10)*i+tft_width) for i in range(1,8)]

# Функция для управления сервоприводами
def set_servo_angle(servo, angle):
    servo.move(angle)

def servo_stop():
    """
    остановить серво
    """
    servo1.stop()
    servo2.stop()

# Функция для звуковых эффектов
def trigger_buzzer():
  buzzer.freq(2000) # Send 2KHz sound signal...
  buzzer.duty_u16(32768)  # 50% заполнение
  utime.sleep_ms(20)       # ...for 20 msec
  buzzer.duty_u16(0)

    
def draw_interface_2(energy=0):
    """
    Диаграма активности
    """
    
    width = 14
    indent = 3
    min_height = tft.size()[1]-2
    max_height = tft_width + 30
    start_y = tft.size()[1]-tft_width
    start_x = 5
    
    # Заголовок
    tft.text((20, tft_width + 5),"GHOSTBUSTERS",  BLUE, font)
    
   
    
    for index in range(7):
        height = random.randint(max_height, min_height)
        procent = int(((min_height-height)/min_height)*100)

        color = GREEN
        tft.fillrect((start_x, max_height), (width, start_y), BLACK)
        tft.fillrect((start_x, height), (width, start_y), color)
        tft.text((start_x, tft_width + 15),f"{procent:2}|",  RED, font)
        start_x = start_x + width + indent
        
def draw_interface(index:int=0, alt_visibel:bool=False):
    """
    Диаграма активности
    :param index - номер точки для отображения
    """
    
    color = GREEN
    radius = 7
    
    point_radius = point_radius_2 if alt_visibel else point_radius_1
    tft.fillcircle(point_radius[index-1], radius, back_color)
    tft.fillcircle(point_radius[index], radius, color)
    tft.fillcircle(point_radius[index], radius-2, tft.color(225, 247, 231))
    
def backgroung():
    """
Отрисовываем сетку заднего фона
"""
    
    tft.fill(back_color)
    
    for inx in range(int(tft.size()[1]/12)):
        tft.line((0,10*inx+tft_width),(tft.size()[0],10*inx+tft_width), grid_color)
        tft.line((10*inx,0),(10*inx, tft.size()[1]), grid_color)
    
   

    
# Инициализация
def init():
    # Выключить все светодиоды
    for led in antenna_leds:
        led.off()
    for led in red_leds:
        led.off()
    yellow_led.off()
    green_led.off()
    
    # Установить сервоприводы в среднее положение
    close_wings()
    
    # Инициализация дисплея
    tft.fill(BLACK)
    backgroung()
    
    # Звук при включении
    trigger_buzzer()
    
def close_wings():
    """
Закрыть крылья
"""
    
    servo_angle = 0
    set_servo_angle(servo1, servo_angle)
    set_servo_angle(servo2, max_servo_angle-servo_angle)

        
def wing_led(led_inx:int = 0):
    """
    Метод мегание рогов
    :param led_inx - номер диода для влключения
    """

    off_all_led()
    antenna_leds[led_inx].value(True)
        
def off_all_led():
    """
    отключить все светодиоды на крыльях
    """
    
    [led.off() for led in antenna_leds]

# Основной цикл
def main():
    init()
    last_button1_state = 1
    last_button2_state = 1
    
    index_led = 0
    index_time = 0
    cut_index_time = 0
    servo_angle = 0
    
    active = True
    red_leds[2].on()
    
    while active:
        # Обработка кнопок
        button1_state = button1.value()
        button2_state = button2.value()
        
        if index_led >6:
           index_led = 0
                  
        
        servo_angle=time_angle[index_time][1]
        
        wing_led(index_led)
        trigger_buzzer()
        draw_interface(index_led, False)
        #draw_interface_2()
        index_led +=1
        
        if button1_state != last_button1_state and button1_state == 0:
            # Вторая кнопка - сброс/выключение
            index_time +=1
            red_leds[0].on()
            
        if button2_state != last_button2_state and button2_state == 0 and index_time==0:
            init()
            close_wings()
        
        if button2_state != last_button2_state and button2_state == 0:
            # Вторая кнопка - сброс/выключение                       
            index_time -=1
            red_leds[1].on()
            
        if index_time != cut_index_time:   
            set_servo_angle(servo1, servo_angle)
            set_servo_angle(servo2, max_servo_angle - servo_angle)
        
        last_button1_state = button1_state
        last_button2_state = button2_state
        if index_time > 6:
            index_time = 6
        elif index_time <0:
            index_time = 0
        tft.text((20, tft_width + 5),f"{index_time} = {time_angle[index_time]}",  RED, font)
                
        time_val=time_angle[index_time][0]
        utime.sleep_ms(time_val)
        red_leds[0].off()
        red_leds[1].off()
        cut_index_time = index_time
        servo_stop()

if __name__ == "__main__":
    main()