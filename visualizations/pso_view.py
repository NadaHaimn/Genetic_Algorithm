from PySide6.QtWidgets import QWidget, QGraphicsView, QGraphicsScene, QGraphicsEllipseItem, QGraphicsLineItem
from PySide6.QtGui import QPen, QBrush, QColor


class PSOView(QGraphicsView):
    def __init__(self, bounds=(-5,5), parent=None):
        super().__init__(parent)
        self.bounds = bounds
        self.scene = QGraphicsScene(self)
        self.setScene(self.scene)
        self.particles = []

    def update_swarm(self, swarm):
        # swarm: list of (pos, vel)
        for it in self.particles:
            self.scene.removeItem(it)
        self.particles = []
        for pos, vel in swarm:
            x = (pos[0]-self.bounds[0])/(self.bounds[1]-self.bounds[0])*300
            y = (pos[1]-self.bounds[0])/(self.bounds[1]-self.bounds[0])*300
            e = QGraphicsEllipseItem(-4,-4,8,8)
            e.setPos(x, y)
            e.setBrush(QBrush(QColor('#60a5fa')))
            self.scene.addItem(e)
            self.particles.append(e)
