from PySide6.QtWidgets import QGraphicsView, QGraphicsScene, QGraphicsRectItem, QGraphicsPixmapItem, QGraphicsTextItem
from PySide6.QtGui import QColor, QBrush, QPen, QPixmap
from PySide6.QtCore import QRectF


class ChessboardView(QGraphicsView):
    def __init__(self, n=8, parent=None):
        super().__init__(parent)
        self.n = n
        self.cell = 50
        self.scene = QGraphicsScene(self)
        self.setScene(self.scene)
        self.queen_items = []
        self._draw_board()

    def _draw_board(self):
        self.scene.clear()
        for r in range(self.n):
            for c in range(self.n):
                rect = QGraphicsRectItem(c*self.cell, r*self.cell, self.cell, self.cell)
                color = QColor('#f8fafc') if (r+c)%2==0 else QColor('#0b1220')
                rect.setBrush(QBrush(color))
                rect.setPen(QPen(QColor('#0b1220')))
                self.scene.addItem(rect)

    def set_size(self, n):
        self.n = n
        self._draw_board()

    def place_queens(self, positions, highlight_conflicts=None):
        for it in self.queen_items:
            self.scene.removeItem(it)
        self.queen_items = []
        for r, c in enumerate(positions):
            pix = QGraphicsTextItem('♕')
            pix.setDefaultTextColor(QColor('#ef4444') if highlight_conflicts and r in highlight_conflicts else QColor('#10b981'))
            pix.setPos(c*self.cell+8, r*self.cell+2)
            pix.setScale(2.2)
            self.scene.addItem(pix)
            self.queen_items.append(pix)
