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
    has_bgr888 = False
    
    for line in lines:
        stripped = line.strip()
        
        # Remove any legacy rgb-order or rgb565 color parameter overrides
        if stripped.startswith("dtparam=rgb"):
            print("Removing legacy color override parameter...")
            modified = True
            continue
            
        # If it's the existing bgr888 parameter, we preserve it
        if stripped == "dtparam=bgr888":
            has_bgr888 = True
            
        # Revert generic DPI overlay back to standard (without bus-format overrides)
        if "dtoverlay=vc4-kms-dpi-generic" in stripped and "bus-format" in stripped:
            print("Reverting generic DPI overlay to remove bus-format override...")
            line = "dtoverlay=vc4-kms-dpi-generic,clock-frequency=25000000\n"
            modified = True
            
        new_lines.append(line)

    # Insert dtparam=bgr888 if it's missing
    if not has_bgr888:
        print("Inserting dtparam=bgr888...")
        insert_idx = -1
        for idx, line in enumerate(new_lines):
            if "dtparam=vactive=360" in line:
                insert_idx = idx + 1
                break
        if insert_idx != -1:
            new_lines.insert(insert_idx, "dtparam=bgr888\n")
        else:
            new_lines.append("dtparam=bgr888\n")
        modified = True

    if not modified:
        print("No changes needed. Configuration is already BGR888.")
        return

    print(f"Writing changes to {config_path}...")
    try:
        with open(config_path, "w") as f:
            f.writelines(new_lines)
        print("Successfully updated boot configuration to BGR888!")
    except Exception as e:
        print(f"ERROR writing file: {e}")
        print("Make sure you run this script with sudo (e.g. sudo ./update_config.py)")
        sys.exit(1)

if __name__ == "__main__":
    main()
