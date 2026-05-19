from PySide6.QtWidgets import QWidget, QGridLayout, QLabel
from PySide6.QtGui import QColor
import numpy as np


class NurseScheduleView(QWidget):
    def __init__(self, num_nurses=6, days=7, parent=None):
        super().__init__(parent)
        self.num_nurses = num_nurses
        self.days = days
        self.grid = QGridLayout()
        self.setLayout(self.grid)

    def update(self, schedule):
        # schedule expected as matrix-like list
        for i in reversed(range(self.grid.count())):
            w = self.grid.takeAt(i).widget()
            if w:
                w.deleteLater()
        arr = np.array(schedule)
        for i in range(arr.shape[0]):
            for j in range(arr.shape[1]):
                lbl = QLabel(str(arr[i,j]))
                lbl.setStyleSheet('padding:6px; border:1px solid #1f2937;')
                self.grid.addWidget(lbl, i, j)
