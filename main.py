import threading
import mouse
import keyboard
import time
    
from pynput import keyboard, mouse
from mss import mss
from PIL import Image
import time
import os
from screeninfo import get_monitors

# -----------------------------
# Konfiguration
# -----------------------------
SCREENSHOT_DIR = "C:\\Users\\patri\\Desktop\\Projekt_UNNAMEND\\screenshots"
STEP_HOTKEY = keyboard.Key.f9

os.makedirs(SCREENSHOT_DIR, exist_ok=True)
request_screenshot = False

steps = []
current_step = {"events": [], "screenshot": None}

sct = mss()

# -----------------------------
# Monitor segmentieren
# -----------------------------
monitor = get_monitors()
monitor_width = monitor[0].width
monitor_height = monitor[0].height

segments = []
segments.append([ "oben links", monitor_width / 3, monitor_height / 3])
segments.append([ "oben mitte", 2 * monitor_width / 3, monitor_height / 3])
segments.append([ "oben rechts", monitor_width, monitor_height / 3])
segments.append([ "mitte links",  monitor_width / 3, 2 * monitor_height / 3] )
segments.append([ "mitte mitte", 2 * monitor_width / 3, 2 * monitor_height / 3])
segments.append([ "mitte rechts", monitor_width, 2* monitor_height / 3])
segments.append([ "unten links", monitor_width / 3, monitor_height])
segments.append([ "unten mitte", 2 * monitor_width / 3, monitor_height])
segments.append([ "unten rechts", monitor_width, monitor_height])

# -----------------------------
# Hilfsfunktionen
# -----------------------------
def save_screenshot(step_number):
    filename = f"{SCREENSHOT_DIR}/step_{step_number}.png"
    screenshot = sct.grab( sct.monitors[1] )
    img = Image.frombytes("RGB", screenshot.size, screenshot.bgra, "raw", "BGRX")
    img.save(filename)
    return filename

def close_step():
    global current_step

    if not current_step["events"]:
        return

    step_number = len(steps) + 1    
    current_step["screenshot"] = save_screenshot(step_number)
    steps.append(current_step)

    print(f"[INFO] Schritt {step_number} abgeschlossen")
    current_step = {"events": [], "screenshot": None}

def map_inputs(x, y, button):
    if button == mouse.Button.left:
        button_name = "linke Maustaste"
    elif button == mouse.Button.right:
        button_name = "rechte Maustaste"
    elif button == mouse.Button.middle:
        button_name = "mittlere Maustaste"
    for segment in segments:
        if segment[1] >= x and segment[2] >= y:
            return segment[0], button_name
        


# -----------------------------
# Event Listener
# -----------------------------
def on_press(key):
    global request_screenshot 
    if key == STEP_HOTKEY:
        request_screenshot = True
        return


    try:
        if current_step["events"][-1].startswith("Geben Sie"):
            current_step["events"][-1] += f"{key.char}"
        else:
            current_step["events"].append(f"Geben Sie ein {key.char}")
    except AttributeError:
        key_str = str(key)
        current_step["events"].append(f"Geben Sie {key_str.replace('Key.', '')} ein")

def on_click(x, y, button, pressed):
    segment_name, button_name = map_inputs(x, y, button)
    if pressed:
        current_step["events"].append(
            f"Drücken Sie die {button_name} {segment_name} auf dem Bildschirm"
        )

# -----------------------------
# Start Listener
# -----------------------------
keyboard_listener = keyboard.Listener(on_press=on_press)
mouse_listener = mouse.Listener(on_click=on_click)

keyboard_listener.start()
mouse_listener.start()

print("Aufzeichnung läuft...")
print("Drücke F9 um einen Schritt abzuschließen")
print("Strg+C zum Beenden")

try:
    while True:
        if request_screenshot:
            request_screenshot = False
            close_step()
        time.sleep(0.1)
except KeyboardInterrupt:
    close_step()
    print("\nAufzeichnung beendet")

# -----------------------------
# Textgenerierung
# -----------------------------
print("\n--- Dokumentation ---\n")

for i, step in enumerate(steps, start=1):
    print(f"Schritt {i}")
    print("-" * 20)
    for event in step["events"]:
        print(f"- {event}")
    print(f"Screenshot: {step['screenshot']}\n")