from PySide6.QtWidgets import QLabel, QVBoxLayout, QFrame


class StatsPanel(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName('card')
        self.best_label = QLabel('Best: -')
        self.generation_label = QLabel('Generation: 0')
        self.population_label = QLabel('Population: 0')
        self.best_label.setObjectName('best_stat')
        self.generation_label.setProperty('class', 'small')
        self.population_label.setProperty('class', 'small')
        l = QVBoxLayout(self)
        l.setContentsMargins(18, 18, 18, 18)
        l.setSpacing(8)
        l.addWidget(self.best_label)
        l.addWidget(self.generation_label)
        l.addWidget(self.population_label)
        l.addStretch()

    def update(self, state: dict):
        if 'generation' in state:
            self.generation_label.setText(f"Generation: {state['generation']}")
        if 'best' in state:
            b = state['best']
            self.best_label.setText(f"Best: {b}")
        if 'population' in state:
            self.population_label.setText(f"Population: {len(state['population'])}")

    def reset(self):
        self.best_label.setText('Best: -')
        self.generation_label.setText('Generation: 0')
        self.population_label.setText('Population: 0')
