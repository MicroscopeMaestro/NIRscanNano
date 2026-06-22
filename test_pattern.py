import os
import sys
import pygame
import time

# Set display variables for Wayland/SDL
os.environ["XDG_RUNTIME_DIR"] = "/run/user/1000"
os.environ["WAYLAND_DISPLAY"] = "wayland-0"

pygame.init()
info = pygame.display.Info()
print("Pygame display info size:", info.current_w, "x", info.current_h)

# Open a window of size 640x360
screen = pygame.display.set_mode((640, 360), pygame.NOFRAME)

# Fill with a bright red color
screen.fill((255, 0, 0))

# Draw a white border
pygame.draw.rect(screen, (255, 255, 255), (10, 10, 620, 340), 5)

font = pygame.font.Font(None, 40)
text = font.render("DLP2000EVM Desktop Projection Test", True, (255, 255, 255))
screen.blit(text, (50, 160))

pygame.display.flip()

# Keep it on screen for 20 seconds
print("Displaying test window for 20s...")
time.sleep(20)
pygame.quit()
