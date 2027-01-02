# MicroPython, ESP32. Import manually. Configure an unused output pin first.
from machine import Pin, PWM
from time import sleep_ms
GPIO = None
CENTER = 1500
US_PER_DEG = 10.0   # example only, calibrate unloaded
DIRECTION = -1
LOW, HIGH = -10, 30
angle = 0
pwm = None

def start():
    global pwm, angle
    if GPIO is None:
        raise ValueError("Choose a free PWM output for your board")
    if pwm is not None:
        return
    pwm = PWM(Pin(GPIO), freq=50, duty_ns=CENTER*1000)
    angle = 0

def tilt(target):
    global angle
    if pwm is None:
        raise RuntimeError("Call start first")
    target = max(LOW,min(HIGH,int(target)))
    while angle != target:
        nxt = angle + (1 if target > angle else -1)
        us = round(CENTER + DIRECTION*nxt*US_PER_DEG)
        if not 1100 <= us <= 1900:
            raise ValueError("Review pulse calibration")
        pwm.duty_ns(us*1000)
        angle = nxt
        sleep_ms(30)

def stop():
    global pwm
    if pwm is not None:
        pwm.deinit()
        pwm = None

