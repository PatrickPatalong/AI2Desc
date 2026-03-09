import os
import keyboard
from screeninfo import get_monitors
from mss import mss



# -----------------------------
# Konfiguration
# -----------------------------
def initialize():
    
    request_screenshot = False

    steps = []
    current_step = {"events": [], "screenshot": None}

    sct = mss()
    
    return request_screenshot, steps, current_step, sct


def segment_desktop():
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

    return segments