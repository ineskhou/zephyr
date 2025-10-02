import serial
import time

SERIAL_PORT = '/dev/ttyACM4'
BAUD_RATE = 153600 * 2
OUTPUT_FILE = 'serial_output.bin'

try:
    with serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=0) as ser, open(OUTPUT_FILE, 'wb') as f:
        print(f"Listening on {SERIAL_PORT} at {BAUD_RATE} baud...")
        
        while True:
            bytes_waiting = ser.in_waiting
            if bytes_waiting > 0:
                data = ser.read(bytes_waiting)
                f.write(data)
                f.flush()
                print(data.decode('utf-8', errors='replace'), end='')  # Show in console
            else:
                time.sleep(0.001)  # avoid high CPU usage

except serial.SerialException as e:
    print(f"Serial error: {e}")
except KeyboardInterrupt:
    print("\nStopped by user.")


