from PySide6.QtCore import QThread
from utils.signals import AlgorithmSignals
import time


class AlgorithmWorker(QThread):
    def __init__(self, generator, speed=1.0):
        super().__init__()
        self.gen = generator
        self.signals = AlgorithmSignals()
        self._running = True
        self._paused = False
        self.speed = speed

    def run(self):
        try:
            for state in self.gen:
                if not self._running:
                    break
                while self._paused:
                    time.sleep(0.05)
                self.signals.update.emit(state)
                time.sleep(max(0.005, 0.2 / max(0.1, self.speed)))
            self.signals.finished.emit({'status': 'done'})
        except Exception as e:
            self.signals.log.emit(f'Worker error: {e}')

    def stop(self):
        self._running = False

    def pause(self):
        self._paused = True

    def resume(self):
        self._paused = False

    def set_speed(self, s: float):
        self.speed = s
