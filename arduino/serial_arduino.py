from time import sleep

import serial
import time
arduino = serial.Serial('COM4', 9600)


time.sleep(1)

with open("rfid_list","r") as f:
    rfid_list = [line.strip() for line in f]

while True:
    if arduino.in_waiting > 0:
        rfid=arduino.readline().decode().strip()
        print("RFID Read",rfid)

        if rfid in rfid_list:
            arduino.write(b'a')
        else:
            arduino.write(b'n')

