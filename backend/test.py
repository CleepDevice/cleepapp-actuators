import RPi.GPIO as GPIO
import time

# Set the GPIO pin numbers
PIN_RELAY_1 = 26 # GPIO16
PIN_RELAY_2 = 20 # GPIO20

# Set the GPIO mode to BCM
GPIO.setmode(GPIO.BCM)

# Setup the GPIO pins as outputs
GPIO.setup(PIN_RELAY_1, GPIO.OUT)
GPIO.setup(PIN_RELAY_2, GPIO.OUT)


try:
    while True:
        print("Turn on all 2 relays")
        GPIO.output(PIN_RELAY_1, GPIO.HIGH)
        GPIO.output(PIN_RELAY_2, GPIO.HIGH)
        time.sleep(1)

        print("Turn off all 2 relays")
        GPIO.output(PIN_RELAY_1, GPIO.LOW)
        GPIO.output(PIN_RELAY_2, GPIO.LOW)
        time.sleep(1)

except KeyboardInterrupt:
    # Cleanup GPIO on keyboard interrupt
    GPIO.cleanup()
