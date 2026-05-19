from PySide6.QtWidgets import QPlainTextEdit


class Console(QPlainTextEdit):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setReadOnly(True)
        self.setPlaceholderText('Algorithm messages appear here.')
        self.setMaximumBlockCount(250)

    def log(self, text: str):
        self.appendPlainText(text)
