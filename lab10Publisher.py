# Mohammad Mujahed : C23502209
# Mena Nguyen : C20418324

import machine
from machine import ADC
from network import WLAN
import time, socket
import requests
from machine import Pin, PWM
import cryptolib
import umqtt.robust as umqtt
import protobuf
import temp_upb2

timer = machine.Timer()

HOSTNAME = '172.20.10.3'
PORT = 8080
TOPIC = 'temp/pico'

# setting wifi
wifi = WLAN(WLAN.IF_STA)
wifi.active(True)

# network name and pwd
ssid = 'Mena'
password = 'hello1234'

temp_sensor = ADC(4)


def connect(
        wifi_obj,
        ssid,
        password,
        timeout=10
):
    wifi_obj.connect(ssid, password)

    while timeout > 0:
        if wifi_obj.status() != 3:
            time.sleep(1)
            timeout -= 1

        else:
            return True

    return False


def read_temp():
    global temp_sensor

    value = temp_sensor.read_u16()
    voltage = value * (3.3 / 2 ** 16)
    temperature = 27 - (voltage - 0.706) / .001721

    return temperature


print(str(read_temp))

if not connect(wifi, ssid, password):
    print('wifi couldn\'t connect')
else:
    print("connected to wifi")

mqtt = umqtt.MQTTClient(
    client_id=b'publish',
    server=HOSTNAME.encode(),
    port=PORT,
    keepalive=7000
)

mqtt.connect()

msgtemp = temp_upb2.Temp()

msgtemp.temp = float(read_temp())
msgtemp.type = time.gmtime(1)

msgtime = temp_upb2.Time()


# msgtime.hour =

def publishData(t):
    temp = read_temp()
    msg = temp_upb2.Temp()
    msg.temp = temp
    msg.type.hour = 1
    msg.type.minute = 2
    msg.type.second = 3
    mqtt.publish(TOPIC, msg.encode())
    # mqtt.publish(TOPIC, str(read_temp()).encode())


timer.init(freq=0.5, mode=machine.Timer.PERIODIC, callback=publishData)