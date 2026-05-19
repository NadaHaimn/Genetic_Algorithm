from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel


class FeatureView(QWidget):
    def __init__(self, feature_names=None, parent=None):
        super().__init__(parent)
        self.feature_names = feature_names or []
        self.layout = QVBoxLayout()
        self.setLayout(self.layout)

    def update(self, mask):
        while self.layout.count():
            w = self.layout.takeAt(0).widget()
            if w:
                w.deleteLater()
        for i, m in enumerate(mask):
            lbl = QLabel(f"{self.feature_names[i] if i < len(self.feature_names) else 'F'+str(i)}: {'ON' if m else 'OFF'}")
            self.layout.addWidget(lbl)
