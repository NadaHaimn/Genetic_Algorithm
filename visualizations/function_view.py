from PySide6.QtWidgets import QWidget, QVBoxLayout
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import numpy as np


class FunctionView(QWidget):
    def __init__(self, func, bounds=(-1,2), parent=None):
        super().__init__(parent)
        self.func = func
        self.bounds = bounds
        self.fig = Figure(figsize=(4,3), dpi=100)
        self.canvas = FigureCanvas(self.fig)
        l = QVBoxLayout()
        l.addWidget(self.canvas)
        self.setLayout(l)
        self.ax = self.fig.add_subplot(111)
        self._draw_background()

    def _draw_background(self):
        x = np.linspace(self.bounds[0], self.bounds[1], 400)
        y = self.func(x)
        self.ax.clear()
        self.ax.plot(x,y, color='#60a5fa')
        self.points = self.ax.scatter([], [], color='#10b981')
        self.canvas.draw()

    def update_population(self, pop):
        xs = pop
        ys = self.func(xs)
        self.points.remove()
        self.points = self.ax.scatter(xs, ys, color='#10b981', s=30)
        self.canvas.draw_idle()
