from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QProgressBar
from PySide6.QtGui import QColor


class KnapsackView(QWidget):
    def __init__(self, items, values, weights, capacity, parent=None):
        super().__init__(parent)
        self.items = items
        self.values = values
        self.weights = weights
        self.capacity = capacity
        self.layout = QVBoxLayout()
        self.top = QLabel(f"Capacity: {capacity}")
        self.layout.addWidget(self.top)
        self.card_area = QVBoxLayout()
        self.layout.addLayout(self.card_area)
        self.setLayout(self.layout)

    def update(self, chromosome):
        # clear
        while self.card_area.count():
            item = self.card_area.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()
        total_weight = 0
        total_val = 0
        for i, sel in enumerate(chromosome):
            h = QHBoxLayout()
            lbl = QLabel(f"{self.items[i]} (w:{self.weights[i]} v:{self.values[i]})")
            prog = QProgressBar()
            prog.setRange(0,1)
            prog.setValue(1 if sel else 0)
            h.addWidget(lbl)
            h.addWidget(prog)
            self.card_area.addLayout(h)
            if sel:
                total_weight += self.weights[i]
                total_val += self.values[i]
        self.top.setText(f"Capacity: {total_weight}/{self.capacity}  Value: {total_val}")
