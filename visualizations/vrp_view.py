from PySide6.QtWidgets import QGraphicsView, QGraphicsScene, QGraphicsEllipseItem, QGraphicsLineItem, QGraphicsTextItem
from PySide6.QtGui import QPen, QColor, QBrush


class VRPView(QGraphicsView):
    def __init__(self, depot, customers: dict, parent=None):
        super().__init__(parent)
        self.depot = depot
        self.customers = customers
        self.scene = QGraphicsScene(self)
        self.setScene(self.scene)
        self._draw()

    def _draw(self):
        self.scene.clear()
        d = QGraphicsEllipseItem(-8,-8,16,16)
        d.setPos(self.depot[0]*50, self.depot[1]*50)
        d.setBrush(QBrush(QColor('#f59e0b')))
        self.scene.addItem(d)
        for cid, (x,y) in self.customers.items():
            e = QGraphicsEllipseItem(-5,-5,10,10)
            e.setPos(x*50, y*50)
            e.setBrush(QBrush(QColor('#60a5fa')))
            self.scene.addItem(e)
            t = QGraphicsTextItem(str(cid))
            t.setPos(x*50+6, y*50-6)
            t.setDefaultTextColor(QColor('#E6EEF3'))
            self.scene.addItem(t)

    def draw_routes(self, routes, colors=None):
        colors = colors or ['#10b981','#60a5fa','#f97316','#a78bfa']
        for r_idx, route in enumerate(routes):
            c = colors[r_idx % len(colors)]
            pen = QPen(QColor(c), 2)
            prev = self.depot
            for cid in route:
                cur = self.customers[cid]
                line = QGraphicsLineItem(prev[0]*50, prev[1]*50, cur[0]*50, cur[1]*50)
                line.setPen(pen)
                self.scene.addItem(line)
                prev = cur
            line = QGraphicsLineItem(prev[0]*50, prev[1]*50, self.depot[0]*50, self.depot[1]*50)
            line.setPen(pen)
            self.scene.addItem(line)
