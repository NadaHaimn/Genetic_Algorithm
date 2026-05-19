import time
from PySide6.QtCore import QObject, Signal


def clamp(v, a, b):
    return max(a, min(b, v))


def now_ms():
    return int(time.time() * 1000)
