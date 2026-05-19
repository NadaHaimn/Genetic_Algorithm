from PySide6.QtWidgets import QGraphicsView, QGraphicsScene, QGraphicsEllipseItem, QGraphicsLineItem, QGraphicsTextItem
from PySide6.QtGui import QPen, QColor, QBrush
import math


class GraphView(QGraphicsView):
    def __init__(self, G, parent=None):
        super().__init__(parent)
        self.G = G
        self.scene = QGraphicsScene(self)
        self.setScene(self.scene)
        self.pos = None
        self.node_items = {}
        self._layout()

    def _layout(self):
        n = self.G.number_of_nodes()
        self.pos = {}
        R = 120
        for i in range(n):
            a = 2*math.pi*i/n
            x = math.cos(a)*R + 150
            y = math.sin(a)*R + 150
            self.pos[i] = (x,y)
        for i,(x,y) in self.pos.items():
            e = QGraphicsEllipseItem(-10,-10,20,20)
            e.setPos(x,y)
            e.setBrush(QBrush(QColor('#60a5fa')))
            self.scene.addItem(e)
            t = QGraphicsTextItem(str(i))
            t.setPos(x+12,y-6)
            t.setDefaultTextColor(QColor('#E6EEF3'))
            self.scene.addItem(t)
            self.node_items[i] = e
        for u,v in self.G.edges():
            x1,y1 = self.pos[u]
            x2,y2 = self.pos[v]
            line = QGraphicsLineItem(x1,y1,x2,y2)
            line.setPen(QPen(QColor('#334155')))
            self.scene.addItem(line)

    def color_nodes(self, colors):
        for i,col in enumerate(colors):
            if i in self.node_items:
                self.node_items[i].setBrush(QBrush(QColor(col)))
