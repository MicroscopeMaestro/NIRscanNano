#!/usr/bin/env python3
import sys
import time
import smbus2

ADDR = 0x1B

def find_gpio_i2c_bus():
    import os
    base = "/sys/class/i2c-dev"
    if not os.path.exists(base):
        return 5
    for entry in sorted(os.listdir(base)):
        name_file = os.path.join(base, entry, "name")
        try:
            with open(name_file) as f:
                name = f.read().strip()
            if "i2c-gpio" in name.lower() or "00000002.i2c" in name.lower():
                return int(entry.split("-")[1])
        except Exception:
            continue
    if os.path.exists("/dev/i2c-5"):
        return 5
    if os.path.exists("/dev/i2c-4"):
        return 4
    return 5

def wr(bus, cmd, data):
    bus.write_i2c_block_data(ADDR, cmd, data)

def main():
    bus_num = find_gpio_i2c_bus()
    print(f"Connecting to DLPC2607 on I2C bus {bus_num}...")
    try:
        bus = smbus2.SMBus(bus_num)
    except Exception as e:
        print(f"ERROR: Cannot open /dev/i2c-{bus_num}: {e}")
        sys.exit(1)

    # List of hardware solid colors to cycle through
    # [Name, Color bitmask byte for command 0x1A]
    # Bit 0 = Red, Bit 1 = Green, Bit 2 = Blue
    colors = [
        ("RED", 0x01),
        ("GREEN", 0x02),
        ("BLUE", 0x04),
        ("YELLOW (Red+Green)", 0x03),
        ("CYAN (Green+Blue)", 0x06),
        ("MAGENTA (Red+Blue)", 0x05),
        ("WHITE", 0x07),
    ]

    try:
        print("\n=======================================================")
        print("    DLPC2607 Interactive Internal Color Generator      ")
        print("=======================================================")
        print("This tool displays colors generated directly by the projector")
        print("hardware (independent of Raspberry Pi DPI/video signal).")
        print("=======================================================\n")

        for name, bitmask in colors:
            print(f"-> Setting projector output to SOLID {name}...")
            # Pattern 0x00 = Solid field, BitDepth 0x02 = 8-bit
            wr(bus, 0x1A, [0x01, 0x00, 0x02, bitmask])
            
            input(f"   [Displaying {name}]. Press ENTER to switch to next color... ")
            print()

        # Optional extra: checkerboard pattern
        print("-> Setting projector output to Checkerboard...")
        # Pattern 0x04 = Checkerboard
        wr(bus, 0x1A, [0x01, 0x04, 0x02, 0x00])
        input("   [Displaying Checkerboard]. Press ENTER to restore DPI input and exit... ")
        print()

    except KeyboardInterrupt:
        print("\nAborted by user.")
    except Exception as e:
        print(f"\nERROR: {e}")
    finally:
        # Revert to normal input source display mode
        print("-> Reverting to normal DPI input display mode...")
        # Disable test patterns
        wr(bus, 0x1A, [0x00, 0x00, 0x02, 0x00])
        # Re-trigger display source init
        wr(bus, 0x0C, [0x00, 0x00, 0x00, 0x1B])
        wr(bus, 0x0B, [0x00, 0x00, 0x00, 0x00])
        bus.close()
        print("Done. Reverted to DPI desktop screen output.")

if __name__ == "__main__":
    main()
