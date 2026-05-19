from PySide6.QtWidgets import QWidget, QHBoxLayout, QLabel
from PySide6.QtGui import QColor


class GenotypeView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.layout = QHBoxLayout()
        self.setLayout(self.layout)

    def update(self, genotype):
        # clear
        while self.layout.count():
            w = self.layout.takeAt(0).widget()
            if w:
                w.deleteLater()
        for bit in genotype:
            lbl = QLabel(str(bit))
            lbl.setStyleSheet('padding:6px; border-radius:6px; background:#111827;')
            self.layout.addWidget(lbl)
