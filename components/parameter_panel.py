import ast

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDoubleSpinBox,
    QFormLayout,
    QFrame,
    QLabel,
    QLineEdit,
    QPlainTextEdit,
    QScrollArea,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)


class ParameterPanel(QFrame):
    def __init__(self, title='Problem Inputs', subtitle='Edit the scenario, then rebuild the visualization.', parent=None):
        super().__init__(parent)
        self.setObjectName('card')
        self._fields = []
        self._widgets = {}

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(10)

        title_label = QLabel(title)
        title_label.setObjectName('title')
        subtitle_label = QLabel(subtitle)
        subtitle_label.setProperty('class', 'small')
        subtitle_label.setWordWrap(True)

        layout.addWidget(title_label)
        layout.addWidget(subtitle_label)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.NoFrame)

        self.form_container = QWidget()
        self.form_layout = QFormLayout(self.form_container)
        self.form_layout.setLabelAlignment(Qt.AlignLeft)
        self.form_layout.setFormAlignment(Qt.AlignTop)
        self.form_layout.setVerticalSpacing(12)
        self.form_layout.setHorizontalSpacing(14)
        self.scroll.setWidget(self.form_container)

        layout.addWidget(self.scroll)

    def set_fields(self, fields):
        while self.form_layout.rowCount():
            self.form_layout.removeRow(0)

        self._fields = list(fields)
        self._widgets = {}

        for spec in self._fields:
            name = spec['name']
            label = spec.get('label', name.replace('_', ' ').title())
            field_type = spec.get('type', 'text')
            default = spec.get('default')

            if field_type == 'int':
                widget = QSpinBox()
                widget.setRange(spec.get('min', -999999), spec.get('max', 999999))
                widget.setSingleStep(spec.get('step', 1))
                if default is not None:
                    widget.setValue(int(default))
            elif field_type == 'float':
                widget = QDoubleSpinBox()
                widget.setDecimals(spec.get('decimals', 4))
                widget.setRange(spec.get('min', -1e9), spec.get('max', 1e9))
                widget.setSingleStep(spec.get('step', 0.1))
                if default is not None:
                    widget.setValue(float(default))
            elif field_type == 'choice':
                widget = QComboBox()
                options = spec.get('options', [])
                for option in options:
                    if isinstance(option, dict):
                        option_label = option.get('label', str(option.get('value')))
                        option_value = option.get('value', option_label)
                    else:
                        option_label = str(option)
                        option_value = option
                    widget.addItem(option_label, option_value)
                if default is not None:
                    for index in range(widget.count()):
                        if widget.itemData(index) == default:
                            widget.setCurrentIndex(index)
                            break
            elif field_type == 'bool':
                widget = QCheckBox()
                widget.setChecked(bool(default))
            elif field_type == 'literal':
                widget = QPlainTextEdit()
                widget.setFixedHeight(spec.get('height', 84))
                widget.setPlaceholderText(spec.get('placeholder', 'Enter a Python literal'))
                if default is not None:
                    widget.setPlainText(repr(default))
            else:
                widget = QLineEdit()
                widget.setPlaceholderText(spec.get('placeholder', ''))
                if default is not None:
                    widget.setText(str(default))

            self._widgets[name] = (spec, widget)
            label_widget = QLabel(label)
            label_widget.setWordWrap(True)
            self.form_layout.addRow(label_widget, widget)

    def values(self):
        parsed = {}
        for name, (spec, widget) in self._widgets.items():
            field_type = spec.get('type', 'text')
            label = spec.get('label', name.replace('_', ' ').title())

            try:
                if field_type == 'int':
                    parsed[name] = int(widget.value())
                elif field_type == 'float':
                    parsed[name] = float(widget.value())
                elif field_type == 'choice':
                    parsed[name] = widget.currentData()
                elif field_type == 'bool':
                    parsed[name] = widget.isChecked()
                elif field_type == 'literal':
                    raw = widget.toPlainText().strip()
                    parsed[name] = ast.literal_eval(raw) if raw else spec.get('default')
                else:
                    parsed[name] = widget.text().strip()
            except Exception as exc:
                raise ValueError(f"{label}: {exc}") from exc

        return parsed
