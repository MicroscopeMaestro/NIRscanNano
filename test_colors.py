#!/usr/bin/env python3
import pygame
import sys

def main():
    pygame.init()
    
    # Hide the mouse cursor for a cleaner full-screen solid presentation
    pygame.mouse.set_visible(False)
    
    # Open full screen
    try:
        screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
    except Exception as e:
        print(f"Error initializing full-screen display: {e}")
        print("Falling back to windowed mode...")
        screen = pygame.display.set_mode((640, 360))

    colors = [
        ("RED", (0, 0, 255)),     # Swapped to Blue internally so it projects as Red
        ("GREEN", (0, 255, 0)),
        ("BLUE", (255, 0, 0)),    # Swapped to Red internally so it projects as Blue
        ("WHITE", (255, 255, 255)),
        ("BLACK", (0, 0, 0))
    ]
    
    current_index = 0
    
    # Define a helper function to refresh display and log status
    def show_color():
        name, val = colors[current_index]
        screen.fill(val)
        pygame.display.flip()
        print(f"-> Now displaying solid: {name} (expected screen color: {name})")
        print("   [Auto-cycling every 2 seconds. Press ESC or Q to exit]")

    # Set up a user event timer for automatic transition (2000 milliseconds)
    AUTO_CYCLE_EVENT = pygame.USEREVENT + 1
    pygame.time.set_timer(AUTO_CYCLE_EVENT, 2000)

    # Show first color
    show_color()

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_ESCAPE, pygame.K_q):
                    running = False
                elif event.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_RIGHT):
                    # Manual override cycle forward
                    current_index = (current_index + 1) % len(colors)
                    show_color()
                elif event.key == pygame.K_LEFT:
                    # Manual override cycle backward
                    current_index = (current_index - 1) % len(colors)
                    show_color()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                current_index = (current_index + 1) % len(colors)
                show_color()
            elif event.type == AUTO_CYCLE_EVENT:
                # Timer triggered transition
                current_index = (current_index + 1) % len(colors)
                show_color()

    pygame.quit()
    print("Color test exited.")

if __name__ == "__main__":
    main()
