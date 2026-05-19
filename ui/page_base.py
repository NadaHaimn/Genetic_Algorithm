from PySide6.QtCore import Qt
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QFrame, QLabel, QPushButton, QSizePolicy
from components.control_panel import ControlPanel
from components.stats_panel import StatsPanel
from components.console import Console
from components.live_chart import LiveChart
from workers.worker import AlgorithmWorker
from components.parameter_panel import ParameterPanel


class PageBase(QWidget):
    problem_title = 'Problem'
    problem_description = 'Tune the inputs, rebuild the scenario, then run the search.'

    def __init__(self, parent=None):
        super().__init__(parent)
        self.algorithm = None
        self.worker = None
        self.current_view = None
        self.speed = 1.0

        self.layout = QHBoxLayout(self)
        self.layout.setContentsMargins(18, 18, 18, 18)
        self.layout.setSpacing(18)

        self.left = QVBoxLayout()
        self.right = QVBoxLayout()
        self.left.setSpacing(14)
        self.right.setSpacing(14)

        self.layout.addLayout(self.left, 3)
        self.layout.addLayout(self.right, 1)

        header = QFrame()
        header.setObjectName('card')
        header_layout = QVBoxLayout(header)
        header_layout.setContentsMargins(18, 18, 18, 18)
        header_layout.setSpacing(6)
        self.title_label = QLabel(self.problem_title)
        self.title_label.setObjectName('title')
        self.description_label = QLabel(self.problem_description)
        self.description_label.setProperty('class', 'small')
        self.description_label.setWordWrap(True)
        header_layout.addWidget(self.title_label)
        header_layout.addWidget(self.description_label)

        self.parameter_panel = ParameterPanel()
        self.apply_button = QPushButton('Apply Inputs')
        self.apply_button.clicked.connect(self.rebuild_problem)

        self.view_card = QFrame()
        self.view_card.setObjectName('card')
        self.view_layout = QVBoxLayout(self.view_card)
        self.view_layout.setContentsMargins(18, 18, 18, 18)
        self.view_layout.setSpacing(0)
        self.view_placeholder = QLabel('Apply inputs to load the visualization.')
        self.view_placeholder.setAlignment(Qt.AlignCenter)
        self.view_placeholder.setProperty('class', 'small')
        self.view_layout.addWidget(self.view_placeholder)

        self.controls = ControlPanel()
        self.stats = StatsPanel()
        self.chart = LiveChart()
        self.console = Console()

        self.left.addWidget(header)
        self.left.addWidget(self.parameter_panel)
        self.left.addWidget(self.apply_button)
        self.left.addWidget(self.controls)
        self.left.addWidget(self.view_card, 1)

        self.right.addWidget(self.stats)
        self.right.addWidget(self.chart)
        self.right.addWidget(self.console)

        self.controls.start.connect(self.on_start)
        self.controls.pause.connect(self.on_pause)
        self.controls.reset.connect(self.on_reset)
        self.controls.speed_changed.connect(self.on_speed)

    def on_start(self):
        if self.worker and self.worker.isRunning():
            self.worker.resume()
            self.console.log('Resumed')
            return
        if self.algorithm is None:
            self.rebuild_problem()
        if self.algorithm is None:
            return
        self.worker = AlgorithmWorker(self.algorithm.run(), speed=self.speed)
        self.worker.signals.update.connect(self.on_update)
        self.worker.signals.finished.connect(self.on_finished)
        self.worker.signals.log.connect(self.console.log)
        self.worker.start()
        self.console.log('Started')

    def on_pause(self):
        if self.worker:
            self.worker.pause()
            self.console.log('Paused')

    def on_reset(self):
        self.rebuild_problem()

    def rebuild_problem(self):
        self._stop_worker()
        try:
            params = self.parameter_panel.values()
            self.algorithm = self.build_problem(params)
            view = self.create_problem_view(params)
            self.set_problem_view(view)
            self.stats.reset()
            self.chart.reset()
            self.console.log('Inputs applied and problem rebuilt')
        except Exception as exc:
            self.algorithm = None
            self.console.log(f'Failed to rebuild problem: {exc}')

    def _stop_worker(self):
        if self.worker:
            self.worker.stop()
            self.worker = None

    def set_problem_view(self, widget):
        while self.view_layout.count():
            item = self.view_layout.takeAt(0)
            child = item.widget()
            if child is not None:
                child.setParent(None)
        if widget is None:
            self.view_layout.addWidget(self.view_placeholder)
            self.current_view = None
            return
        widget.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.current_view = widget
        self.view_layout.addWidget(widget)

    def on_speed(self, s: float):
        self.speed = s
        if self.worker:
            self.worker.set_speed(s)
        self.console.log(f'Speed set to {s:.2f}')

    def on_update(self, state: dict):
        self.stats.update(state)
        self.update_visualization(state)

    def on_finished(self, res):
        self.console.log('Finished')

    def parameter_schema(self):
        return []

    def build_problem(self, params):
        raise NotImplementedError()

    def create_problem_view(self, params):
        return None

    def update_visualization(self, state: dict):
        pass
