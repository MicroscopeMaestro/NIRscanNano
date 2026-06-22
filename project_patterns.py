#!/usr/bin/env python3
import os
import sys
import pygame
import time
import threading

# Set display variables for Wayland/SDL on Raspberry Pi 5
os.environ["XDG_RUNTIME_DIR"] = "/run/user/1000"
os.environ["WAYLAND_DISPLAY"] = "wayland-0"

# Resolution for DLP2000EVM
WIDTH, HEIGHT = 640, 360

# Global control variables
running = True
stdin_command = None
current_idx = 0

def stdin_listener():
    global stdin_command, running
    while running:
        try:
            line = sys.stdin.readline().strip().lower()
            if line:
                stdin_command = line
            if line in ('q', 'exit', 'quit'):
                running = False
                break
        except Exception:
            break

def draw_grid(screen):
    screen.fill((0, 0, 0))
    grid_size = 40
    # Draw vertical lines
    for x in range(0, WIDTH, grid_size):
        pygame.draw.line(screen, (255, 255, 255), (x, 0), (x, HEIGHT), 1)
    # Draw horizontal lines
    for y in range(0, HEIGHT, grid_size):
        pygame.draw.line(screen, (255, 255, 255), (0, y), (WIDTH, y), 1)
    # Draw border
    pygame.draw.rect(screen, (0, 255, 0), (0, 0, WIDTH, HEIGHT), 2)
    # Draw center crosshair
    pygame.draw.line(screen, (0, 0, 255), (WIDTH // 2, 0), (WIDTH // 2, HEIGHT), 2)
    pygame.draw.line(screen, (0, 0, 255), (0, HEIGHT // 2), (WIDTH, HEIGHT // 2), 2)

def draw_checkerboard(screen):
    screen.fill((0, 0, 0))
    size = 40
    for x in range(0, WIDTH, size):
        for y in range(0, HEIGHT, size):
            if ((x // size) + (y // size)) % 2 == 0:
                pygame.draw.rect(screen, (255, 255, 255), (x, y, size, size))

def draw_color_bars(screen):
    colors = [
        (255, 255, 255),  # White
        (0, 255, 255),    # Yellow -> Swapped to Cyan internally so it projects as Yellow
        (255, 255, 0),    # Cyan -> Swapped to Yellow internally so it projects as Cyan
        (0, 255, 0),      # Green
        (255, 0, 255),    # Magenta
        (0, 0, 255),      # Red -> Swapped to Blue internally so it projects as Red
        (255, 0, 0),      # Blue -> Swapped to Red internally so it projects as Blue
        (0, 0, 0)         # Black
    ]
    bar_width = WIDTH // len(colors)
    for i, color in enumerate(colors):
        pygame.draw.rect(screen, color, (i * bar_width, 0, bar_width, HEIGHT))

def draw_gradient(screen):
    for x in range(WIDTH):
        val = int((x / WIDTH) * 255)
        pygame.draw.line(screen, (val, val, val), (x, 0), (x, HEIGHT))

def draw_solid_color(screen, color):
    screen.fill(color)

def draw_focus_pattern(screen):
    screen.fill((0, 0, 0))
    center = (WIDTH // 2, HEIGHT // 2)
    # Draw concentric circles
    for r in range(20, 180, 20):
        pygame.draw.circle(screen, (255, 255, 255), center, r, 1)
    
    # Draw diagonals
    pygame.draw.line(screen, (255, 255, 255), (0, 0), (WIDTH, HEIGHT), 1)
    pygame.draw.line(screen, (255, 255, 255), (0, HEIGHT), (WIDTH, 0), 1)
    # Draw central lines
    pygame.draw.line(screen, (255, 255, 255), (WIDTH // 2, 0), (WIDTH // 2, HEIGHT), 1)
    pygame.draw.line(screen, (255, 255, 255), (0, HEIGHT // 2), (WIDTH, HEIGHT // 2), 1)
    
    # Draw text in corners to check focus
    font = pygame.font.SysFont(None, 24)
    texts = [
        ("TL Corner", (10, 10)),
        ("TR Corner", (WIDTH - 100, 10)),
        ("BL Corner", (10, HEIGHT - 25)),
        ("BR Corner", (WIDTH - 100, HEIGHT - 25)),
        ("DLP2000 Center Focus Test", (WIDTH // 2 - 110, HEIGHT // 2 - 8))
    ]
    for txt, pos in texts:
        render = font.render(txt, True, (0, 255, 0))
        screen.blit(render, pos)

def main():
    global running, stdin_command, current_idx
    pygame.init()
    
    # Enable double buffering for smooth rendering
    screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.NOFRAME | pygame.DOUBLEBUF)
    pygame.display.set_caption("DLP2000EVM Projection Tool")
    
    clock = pygame.time.Clock()
    
    patterns = ["grid", "checkerboard", "color_bars", "gradient", "focus", "red", "green", "blue", "white", "black"]
    current_idx = 0
    
    # Load custom image if passed as parameter
    custom_image = None
    if len(sys.argv) > 1:
        img_path = sys.argv[1]
        if os.path.exists(img_path):
            try:
                img = pygame.image.load(img_path)
                custom_image = pygame.transform.scale(img, (WIDTH, HEIGHT))
                patterns.insert(0, "custom_image")
                print(f"Loaded custom image: {img_path}")
            except Exception as e:
                print(f"Failed to load image {img_path}: {e}")
        else:
            print(f"File not found: {img_path}")
            
    print("\n==================================================")
    print("      DLP2000EVM Interactive Projection Tool      ")
    print("==================================================")
    print("SSH/Terminal Commands (type and press ENTER):")
    print("  'n' or 'next'       - Cycle next pattern")
    print("  'p' or 'prev'       - Cycle previous pattern")
    print("  'g' or 'grid'       - Jump to Grid pattern")
    print("  'c' or 'checker'    - Jump to Checkerboard")
    print("  'b' or 'bars'       - Jump to Color Bars")
    print("  'f' or 'focus'      - Jump to Focus Pattern")
    print("  '1' to '5'          - Solid Colors (R, G, B, W, Bl)")
    print("  'q' or 'quit'       - Quit application")
    print("==================================================")
    print("Pygame Window Controls (when focused on GUI):")
    print("  [SPACE] / [RIGHT]   - Cycle next pattern")
    print("  [LEFT]              - Cycle previous pattern")
    print("  [ESC] / [Q]         - Quit application")
    print("==================================================\n")

    # Start the standard input listener thread for SSH control
    t = threading.Thread(target=stdin_listener, daemon=True)
    t.start()

    while running:
        # 1. Handle Pygame Window Events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_ESCAPE, pygame.K_q):
                    running = False
                elif event.key in (pygame.K_SPACE, pygame.K_RIGHT):
                    current_idx = (current_idx + 1) % len(patterns)
                elif event.key == pygame.K_LEFT:
                    current_idx = (current_idx - 1) % len(patterns)
                elif event.key == pygame.K_g:
                    if "grid" in patterns: current_idx = patterns.index("grid")
                elif event.key == pygame.K_c:
                    if "checkerboard" in patterns: current_idx = patterns.index("checkerboard")
                elif event.key == pygame.K_b:
                    if "color_bars" in patterns: current_idx = patterns.index("color_bars")
                elif event.key == pygame.K_f:
                    if "focus" in patterns: current_idx = patterns.index("focus")
                elif event.key == pygame.K_1:
                    if "red" in patterns: current_idx = patterns.index("red")
                elif event.key == pygame.K_2:
                    if "green" in patterns: current_idx = patterns.index("green")
                elif event.key == pygame.K_3:
                    if "blue" in patterns: current_idx = patterns.index("blue")
                elif event.key == pygame.K_4:
                    if "white" in patterns: current_idx = patterns.index("white")
                elif event.key == pygame.K_5:
                    if "black" in patterns: current_idx = patterns.index("black")

        # 2. Handle Terminal Commands over SSH
        if stdin_command:
            cmd = stdin_command
            stdin_command = None
            if cmd in ("q", "quit", "exit"):
                running = False
            elif cmd in ("n", "next"):
                current_idx = (current_idx + 1) % len(patterns)
                print(f"-> Pattern: {patterns[current_idx]}")
            elif cmd in ("p", "prev"):
                current_idx = (current_idx - 1) % len(patterns)
                print(f"-> Pattern: {patterns[current_idx]}")
            elif cmd in ("g", "grid"):
                if "grid" in patterns:
                    current_idx = patterns.index("grid")
                    print("-> Pattern: grid")
            elif cmd in ("c", "checker", "checkerboard"):
                if "checkerboard" in patterns:
                    current_idx = patterns.index("checkerboard")
                    print("-> Pattern: checkerboard")
            elif cmd in ("b", "bars", "color_bars"):
                if "color_bars" in patterns:
                    current_idx = patterns.index("color_bars")
                    print("-> Pattern: color_bars")
            elif cmd in ("f", "focus"):
                if "focus" in patterns:
                    current_idx = patterns.index("focus")
                    print("-> Pattern: focus")
            elif cmd == "1":
                if "red" in patterns:
                    current_idx = patterns.index("red")
                    print("-> Pattern: red")
            elif cmd == "2":
                if "green" in patterns:
                    current_idx = patterns.index("green")
                    print("-> Pattern: green")
            elif cmd == "3":
                if "blue" in patterns:
                    current_idx = patterns.index("blue")
                    print("-> Pattern: blue")
            elif cmd == "4":
                if "white" in patterns:
                    current_idx = patterns.index("white")
                    print("-> Pattern: white")
            elif cmd == "5":
                if "black" in patterns:
                    current_idx = patterns.index("black")
                    print("-> Pattern: black")

        # Draw pattern
        pattern = patterns[current_idx]
        if pattern == "custom_image" and custom_image:
            screen.blit(custom_image, (0, 0))
        elif pattern == "grid":
            draw_grid(screen)
        elif pattern == "checkerboard":
            draw_checkerboard(screen)
        elif pattern == "color_bars":
            draw_color_bars(screen)
        elif pattern == "gradient":
            draw_gradient(screen)
        elif pattern == "focus":
            draw_focus_pattern(screen)
        elif pattern == "red":
            draw_solid_color(screen, (0, 0, 255))
        elif pattern == "green":
            draw_solid_color(screen, (0, 255, 0))
        elif pattern == "blue":
            draw_solid_color(screen, (255, 0, 0))
        elif pattern == "white":
            draw_solid_color(screen, (255, 255, 255))
        elif pattern == "black":
            draw_solid_color(screen, (0, 0, 0))
            
        pygame.display.flip()
        clock.tick(30) # cap at 30 FPS to save CPU cycles

    pygame.quit()
    print("Projection tool closed.")

if __name__ == "__main__":
    main()
