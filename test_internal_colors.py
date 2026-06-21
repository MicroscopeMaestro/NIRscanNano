#!/usr/bin/env python3
import time
import sys
import smbus2

ADDR = 0x1B
bus_num = 5

def wr(bus, cmd, data):
    bus.write_i2c_block_data(ADDR, cmd, data)

def main():
    print(f"Testing internal hardware test patterns on I2C bus {bus_num}...")
    try:
        bus = smbus2.SMBus(bus_num)
    except Exception as e:
        print(f"ERROR: Cannot open /dev/i2c-{bus_num}: {e}")
        sys.exit(1)

    try:
        # Pattern 0 = Solid field
        # Bitmask for PatternColor (Byte 3):
        #   Bit 0: Red (1=on, 0=off)
        #   Bit 1: Green (1=on, 0=off)
        #   Bit 2: Blue (1=on, 0=off)

        # 1. Solid Red
        print("-> Displaying internal SOLID RED...")
        wr(bus, 0x1A, [0x01, 0x00, 0x02, 0x01])
        time.sleep(4)

        # 2. Solid Green
        print("-> Displaying internal SOLID GREEN...")
        wr(bus, 0x1A, [0x01, 0x00, 0x02, 0x02])
        time.sleep(4)

        # 3. Solid Blue
        print("-> Displaying internal SOLID BLUE...")
        wr(bus, 0x1A, [0x01, 0x00, 0x02, 0x04])
        time.sleep(4)

        # 4. Solid White
        print("-> Displaying internal SOLID WHITE...")
        wr(bus, 0x1A, [0x01, 0x00, 0x02, 0x07])
        time.sleep(4)

        # Revert to normal input source display mode
        print("-> Reverting to normal DPI input display mode...")
        # Disable test patterns
        wr(bus, 0x1A, [0x00, 0x00, 0x02, 0x00])
        # Re-trigger display source init
        wr(bus, 0x0C, [0x00, 0x00, 0x00, 0x1B])
        wr(bus, 0x0B, [0x00, 0x00, 0x00, 0x00])
        print("Done. Reverted to DPI desktop screen output.")

    except Exception as e:
        print(f"ERROR: {e}")
    finally:
        bus.close()

if __name__ == "__main__":
    main()
