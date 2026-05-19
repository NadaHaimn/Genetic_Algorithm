from PySide6.QtWidgets import QGraphicsView, QGraphicsScene, QGraphicsEllipseItem, QGraphicsLineItem, QGraphicsTextItem
from PySide6.QtGui import QPen, QColor, QBrush
from PySide6.QtCore import QRectF


class TSPView(QGraphicsView):
    def __init__(self, coords, labels=None, parent=None):
        super().__init__(parent)
        self.coords = coords
        self.labels = labels or list(range(len(coords)))
        self.scene = QGraphicsScene(self)
        self.setScene(self.scene)
        self.node_items = []
        self.edge_items = []
        self._draw_nodes()

    def _draw_nodes(self):
        self.scene.clear()
        self.node_items = []
        for i, (x,y) in enumerate(self.coords):
            e = QGraphicsEllipseItem(-6, -6, 12, 12)
            e.setPos(x*50, y*50)
            e.setBrush(QBrush(QColor('#60a5fa')))
            e.setPen(QPen(QColor('#111827')))
            self.scene.addItem(e)
            t = QGraphicsTextItem(str(self.labels[i]))
            t.setPos(x*50+8, y*50-8)
            t.setDefaultTextColor(QColor('#E6EEF3'))
            self.scene.addItem(t)
            self.node_items.append(e)

    def draw_route(self, perm, color='#10b981'):
        for it in self.edge_items:
            self.scene.removeItem(it)
        self.edge_items = []
        pen = QPen(QColor(color), 2)
        for i in range(len(perm)):
            a = self.coords[perm[i]]
            b = self.coords[perm[(i+1)%len(perm)]]
            line = QGraphicsLineItem(a[0]*50, a[1]*50, b[0]*50, b[1]*50)
            line.setPen(pen)
            self.scene.addItem(line)
            self.edge_items.append(line)
