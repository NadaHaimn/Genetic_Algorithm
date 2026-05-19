import pyqtgraph as pg
from PySide6.QtWidgets import QFrame, QVBoxLayout


class LiveChart(QFrame):
    def __init__(self, parent=None, title='Fitness'):
        super().__init__(parent)
        self.setObjectName('card')
        self.plot = pg.PlotWidget(title=title)
        self.plot.setBackground('#0b1220')
        self.plot.showGrid(x=True, y=True, alpha=0.25)
        self.plot.setMenuEnabled(False)
        self.plot.setMouseEnabled(x=False, y=False)
        self.plot.setLabel('left', 'Score', color='#9CA3AF')
        self.plot.setLabel('bottom', 'Generation', color='#9CA3AF')
        self.curve_best = self.plot.plot(pen=pg.mkPen('#10b981', width=3))
        self.curve_mean = self.plot.plot(pen=pg.mkPen('#60a5fa', width=2))
        l = QVBoxLayout(self)
        l.setContentsMargins(18, 18, 18, 18)
        l.addWidget(self.plot)
        self.data_best = []
        self.data_mean = []

    def add_point(self, best, mean=None):
        self.data_best.append(best)
        if mean is not None:
            self.data_mean.append(mean)
        self.curve_best.setData(self.data_best)
        if self.data_mean:
            self.curve_mean.setData(self.data_mean)

    def reset(self):
        self.data_best.clear()
        self.data_mean.clear()
        self.curve_best.setData([])
        self.curve_mean.setData([])
