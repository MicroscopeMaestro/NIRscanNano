#!/usr/bin/env python3
import sys

config_path = "/boot/firmware/config.txt"

def main():
    print(f"Reading {config_path}...")
    try:
        with open(config_path, "r") as f:
            lines = f.readlines()
    except Exception as e:
        print(f"ERROR reading file: {e}")
        sys.exit(1)

    new_lines = []
    modified = False
    has_dpi_overlay = False
    has_i2c_overlay = False
    
    for line in lines:
        stripped = line.strip()
        
        # Remove any legacy parameter overrides or alternate I2C configurations
        if (stripped.startswith("dtparam=rgb-order") or 
            stripped == "dtparam=bgr888" or 
            stripped == "dtparam=rgb888" or
            "dtoverlay=i2c3-pi5" in stripped):
            print(f"Removing config: {stripped}...")
            modified = True
            continue
            
        # Target the vc4-kms-dpi-generic overlay and ensure it uses default RGB666
        if "dtoverlay=vc4-kms-dpi-generic" in stripped:
            target = "dtoverlay=vc4-kms-dpi-generic,clock-frequency=25000000"
            if stripped != target:
                print(f"Updating generic DPI overlay to 18-bit default RGB666...")
                line = target + "\n"
                modified = True
            has_dpi_overlay = True
            
        # Target the i2c-gpio overlay and configure sda=23, scl=24
        if "dtoverlay=i2c-gpio" in stripped:
            target = "dtoverlay=i2c-gpio,i2c_gpio_sda=23,i2c_gpio_scl=24,i2c_gpio_delay_us=5,bus=5"
            if stripped != target:
                print(f"Updating software I2C to SDA=23, SCL=24 on bus 5...")
                line = target + "\n"
                modified = True
            has_i2c_overlay = True

        new_lines.append(line)

    # If DPI overlay is missing, append it
    if not has_dpi_overlay:
        print("Inserting vc4-kms-dpi-generic...")
        new_lines.append("dtoverlay=vc4-kms-dpi-generic,clock-frequency=25000000\n")
        modified = True

    # If I2C overlay is missing, append it
    if not has_i2c_overlay:
        print("Inserting i2c-gpio overlay...")
        new_lines.append("dtoverlay=i2c-gpio,i2c_gpio_sda=23,i2c_gpio_scl=24,i2c_gpio_delay_us=5,bus=5\n")
        modified = True

    if not modified:
        print("No changes needed. Configuration is already correct.")
        return

    print(f"Writing changes to {config_path}...")
    try:
        with open(config_path, "w") as f:
            f.writelines(new_lines)
        print("Successfully updated boot configuration!")
    except Exception as e:
        print(f"ERROR writing file: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
