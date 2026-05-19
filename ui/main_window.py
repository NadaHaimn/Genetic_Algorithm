from PySide6.QtWidgets import QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QListWidget, QStackedWidget, QLabel, QFrame
from PySide6.QtCore import Qt
from ui.page_base import PageBase
from ui.pages.function_page import FunctionPage
from ui.pages.knapsack_page import KnapsackPage
from ui.pages.genotype_page import GenotypePage
from ui.pages.tsp_page import TSPPage
from ui.pages.vrp_page import VRPPage
from ui.pages.nqueens_page import NQueensPage
from ui.pages.nurse_page import NursePage
from ui.pages.graph_page import GraphPage
from ui.pages.feature_page import FeaturePage
from ui.pages.pso_page import PSOPage


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('Genetic Algorithm Visualizer')
        central = QWidget()
        self.setCentralWidget(central)
        h = QVBoxLayout(central)
        h.setContentsMargins(18, 18, 18, 18)
        h.setSpacing(14)

        header = QFrame()
        header.setObjectName('card')
        header_layout = QVBoxLayout(header)
        header_layout.setContentsMargins(18, 18, 18, 18)
        title = QLabel('Genetic Algorithm Visualizer')
        title.setObjectName('title')
        subtitle = QLabel('Edit each problem setup, rebuild it instantly, and watch the population evolve in real time.')
        subtitle.setProperty('class', 'small')
        subtitle.setWordWrap(True)
        header_layout.addWidget(title)
        header_layout.addWidget(subtitle)
        h.addWidget(header)

        body = QHBoxLayout()
        body.setSpacing(18)
        h.addLayout(body, 1)

        sidebar_frame = QFrame()
        sidebar_frame.setObjectName('card')
        sidebar_layout = QVBoxLayout(sidebar_frame)
        sidebar_layout.setContentsMargins(14, 14, 14, 14)

        stack_frame = QFrame()
        stack_frame.setObjectName('card')
        stack_layout = QVBoxLayout(stack_frame)
        stack_layout.setContentsMargins(14, 14, 14, 14)

        self.sidebar = QListWidget()
        self.sidebar.setFixedWidth(260)
        for name in ['Function Opt', 'Knapsack', 'Genotype', 'TSP', 'VRP', 'N-Queens', 'Nurse Scheduling', 'Graph Coloring', 'Feature Selection', 'PSO']:
            self.sidebar.addItem(name)
        self.sidebar.setSpacing(4)
        sidebar_layout.addWidget(self.sidebar)

        self.stack = QStackedWidget()
        self.pages = {
            0: FunctionPage(),
            1: KnapsackPage(),
            2: GenotypePage(),
            3: TSPPage(),
            4: VRPPage(),
            5: NQueensPage(),
            6: NursePage(),
            7: GraphPage(),
            8: FeaturePage(),
            9: PSOPage(),
        }
        for i in range(10):
            self.stack.addWidget(self.pages[i])

        stack_layout.addWidget(self.stack)

        body.addWidget(sidebar_frame)
        body.addWidget(stack_frame, 1)

        self.sidebar.currentRowChanged.connect(self.stack.setCurrentIndex)
        self.sidebar.setCurrentRow(0)
