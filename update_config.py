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
    has_rgb_order = False
    for line in lines:
        stripped = line.strip()
        
        # Replace existing rgb-order parameter with bgr
        if stripped.startswith("dtparam=rgb-order"):
            line = "dtparam=rgb-order=bgr\n"
            has_rgb_order = True
            print("Setting dtparam=rgb-order=bgr...")
            
        new_lines.append(line)

    # If it wasn't present, append it right after the DPI timings
    if not has_rgb_order:
        print("Appending dtparam=rgb-order=bgr...")
        insert_idx = -1
        for idx, line in enumerate(new_lines):
            if "dtparam=vactive=360" in line:
                insert_idx = idx + 1
                break
        if insert_idx != -1:
            new_lines.insert(insert_idx, "dtparam=rgb-order=bgr\n")
        else:
            new_lines.append("dtparam=rgb-order=bgr\n")

    print(f"Writing changes to {config_path}...")
    try:
        with open(config_path, "w") as f:
            f.writelines(new_lines)
        print("Successfully updated boot configuration to BGR color swap!")
    except Exception as e:
        print(f"ERROR writing file: {e}")
        print("Make sure you run this script with sudo (e.g. sudo ./update_config.py)")
        sys.exit(1)

if __name__ == "__main__":
    main()
