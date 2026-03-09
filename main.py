import os
import threading
import mouse
import keyboard
import time
    
from pynput import keyboard, mouse
from PIL import Image
import time


import Initialize

script_dir = os.path.dirname(os.path.abspath(__file__))
SCREENSHOT_DIR = os.path.join(script_dir, "screenshots")
STEP_HOTKEY = keyboard.Key.f9

os.makedirs(SCREENSHOT_DIR, exist_ok=True)

request_screenshot, steps, current_step, sct = Initialize.initialize()

segments = Initialize.segment_desktop()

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

    if current_step["events"]:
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