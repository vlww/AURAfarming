"""Simulated soil sensor.

There is no real probe yet. Readings are calculated from the clock, so every
server and every page shows the same value at the same moment.
"""
import math
import time

STEP_SECONDS = 4
HISTORY_POINTS = 20

# name: (middle, slow swing, small wobble, decimals)
_SENSORS = {
    "moisture": (45.0, 17.0, 1.2, 1),    # %
    "salinity": (1.2, 0.6, 0.05, 2),     # dS/m
    "ph": (6.5, 0.6, 0.04, 2),
    "nitrogen": (56.0, 27.0, 1.5, 1),    # ppm
    "temperature": (23.0, 6.0, 0.3, 1),  # C
}


def reading_at(timestamp):
    t = math.floor(timestamp / STEP_SECONDS) * STEP_SECONDS
    reading = {"t": t}
    for i, (name, (middle, swing, wobble, decimals)) in enumerate(_SENSORS.items()):
        slow = 0.7 * math.sin(t / (510 + 130 * i) + 2.1 * i) + 0.3 * math.sin(t / (170 + 40 * i) + i)
        fast = 0.6 * math.sin(t / 9.1 + 1.7 * i) + 0.4 * math.sin(t / 5.3 + 2.9 * i)
        reading[name] = round(middle + swing * slow + wobble * fast, decimals)
    reading["score"] = soil_score(reading)
    return reading


def latest():
    return reading_at(time.time())


def history():
    now = time.time()
    return [reading_at(now - STEP_SECONDS * i) for i in range(HISTORY_POINTS, 0, -1)]


def soil_score(reading):
    moisture = 100 - abs(reading["moisture"] - 55) * 1.4
    salinity = 100 - max(0, reading["salinity"] - 1.2) * 35
    ph = 100 - abs(reading["ph"] - 6.5) * 22
    nitrogen = min(100, reading["nitrogen"] * 1.1)
    score = moisture * 0.3 + salinity * 0.25 + ph * 0.25 + nitrogen * 0.2
    return max(0, min(100, round(score)))
