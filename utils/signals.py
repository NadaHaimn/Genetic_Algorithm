from PySide6.QtCore import QObject, Signal


class AlgorithmSignals(QObject):
    update = Signal(object)  # emits state dict
    finished = Signal(object)  # final result
    log = Signal(str)
    status = Signal(str)
