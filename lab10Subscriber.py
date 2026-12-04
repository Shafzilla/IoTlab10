# Mohammad Mujahed : C23502209
# Mena Nguyen : C20418324

from machine import I2C, Pin
import machine
from machine import ADC
from network import WLAN
import time, socket
import requests
from machine import Pin, PWM
import cryptolib
import umqtt.robust as umqtt
import temp_upbb2

import lcd1602

# IP address of our MQQT broker
HOSTNAME = '172.20.10.3'
# Port number
PORT = 8080
# MQQT topic to subscribe
TOPIC = 'temp/pico'

temp_sensor = ADC(4)

i2c = I2C(0, sda=Pin(8), scl=Pin(9), freq=100_000)
print([hex(a) for a in i2c.scan()])

lcd = lcd1602.LCD1602(i2c, 0, 2)

# Wifi Connection SetUp
wifi = WLAN(WLAN.IF_STA)
wifi.active(True)

# Wifi Credentials
ssid = 'Mena'
password = 'hello1234'


def connect(
        wifi_obj,
        ssid,
        password,
        timeout=10
):
    wifi_obj.connect(ssid, password)

    while timeout > 0:
        # status() != means its not yet fully connected
        if wifi_obj.status() != 3:
            time.sleep(1)
            timeout -= 1

        else:
            # Successfully connected
            return True

            # Timed out
    return False


def callback(TOPIC, message):
    print(f'I received the message "{message}" for topic "{TOPIC}"')
    lcd.clear()
    try:
        incoming_data = temp_upbb2.Temp.decode(message)
        temp_val = incoming_data.temp
        t = incoming_data.type

        print(f"Decoded Temp: {temp_val}°C at Time: {t.hour:02d}:{t.minute:02d}:{t.second:02d}")

        i = 0

        # Check temperture and control the led
        if temp_val > 25:

            sentence = f"The temperature is {temp_val}: Too hot"

            while i < 48:
                lcd.print(sentence[i:i + 16])
                time.sleep(3)
                lcd.clear()
                i = i + 16


        elif temp_val < 16:
            sentence = f"The temperature is {temp_val}: Too cold"

            while i < 48:
                lcd.print(sentence[i:i + 16])
                time.sleep(3)
                lcd.clear()
                i = i + 16
        elif temp_val > 16 and temp_val < 25:
            sentence = f"The temperature is {temp_val}: right"

            while i < 48:
                lcd.print(sentence[i:i + 16])
                time.sleep(3)
                lcd.clear()
                i = i + 16

    except Exception as e:
        print("Error parsing message:", e)


lcd.display()
lcd.write(1)
lcd.display()
lcd.clear()

lcd.print("hello")
data = b'Hello'

# Run the connection function and verify status
if not connect(wifi, ssid, password):
    print('wifi couldn\'t connect')
else:
    print("connected to wifi")

mqtt = umqtt.MQTTClient(
    client_id=b'Subscribe',
    server=HOSTNAME.encode(),
    port=PORT,
    keepalive=7000  # Keep-alive ping in seconds
)

mqtt.connect()
print("MQQT CONNECT")
mqtt.set_callback(callback)
mqtt.subscribe(b'temp/pico')
print('waiting for message')

try:
    while True:
        mqtt.wait_msg()

except KeyboardInterrupt:
    print("Disconnecting...")
    mqtt.disconnect()


