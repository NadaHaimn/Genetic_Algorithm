from PySide6.QtWidgets import QFrame, QPushButton, QHBoxLayout, QLabel, QSlider, QVBoxLayout
from PySide6.QtCore import Qt, Signal


class ControlPanel(QFrame):
    start = Signal()
    pause = Signal()
    reset = Signal()
    speed_changed = Signal(float)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName('card')
        self.btn_start = QPushButton('Start')
        self.btn_pause = QPushButton('Pause')
        self.btn_reset = QPushButton('Reset')
        self.speed_label = QLabel('Speed')
        self.speed_slider = QSlider(Qt.Horizontal)
        self.speed_slider.setRange(1, 20)
        self.speed_slider.setValue(5)

        h = QHBoxLayout()
        h.setContentsMargins(18, 18, 18, 18)
        h.setSpacing(10)
        h.addWidget(self.btn_start)
        h.addWidget(self.btn_pause)
        h.addWidget(self.btn_reset)
        h.addStretch()
        h.addWidget(self.speed_label)
        h.addWidget(self.speed_slider)

        self.setLayout(h)

        self.btn_start.clicked.connect(lambda: self.start.emit())
        self.btn_pause.clicked.connect(lambda: self.pause.emit())
        self.btn_reset.clicked.connect(lambda: self.reset.emit())
        self.speed_slider.valueChanged.connect(lambda v: self.speed_changed.emit(v/5.0))
