from ui.page_base import PageBase
from algorithms.nqueens import NQueensGA
from visualizations.chessboard_view import ChessboardView


class NQueensPage(PageBase):
    problem_title = 'N-Queens'
    problem_description = 'Adjust board size and evolutionary settings to re-run the chessboard search.'

    def __init__(self):
        super().__init__()
        self.parameter_panel.set_fields(self.parameter_schema())
        self.rebuild_problem()

    def parameter_schema(self):
        return [
            {'name': 'n', 'label': 'Board size', 'type': 'int', 'default': 8, 'min': 4, 'max': 32},
            {'name': 'population_size', 'label': 'Population size', 'type': 'int', 'default': 150, 'min': 4, 'max': 1000},
            {'name': 'generations', 'label': 'Generations', 'type': 'int', 'default': 500, 'min': 1, 'max': 5000},
            {'name': 'mutation_rate', 'label': 'Mutation rate', 'type': 'float', 'default': 0.05, 'min': 0.0, 'max': 1.0, 'step': 0.01, 'decimals': 3},
        ]

    def build_problem(self, params):
        self.ga = NQueensGA(n=params['n'], population_size=params['population_size'], generations=params['generations'], mutation_rate=params['mutation_rate'])
        return self.ga

    def create_problem_view(self, params):
        return ChessboardView(params['n'])

    def update_visualization(self, state: dict):
        if 'best' in state:
            sol = state['best'][0]
            self.current_view.set_size(len(sol))
            self.current_view.place_queens(sol)
        if 'fitness' in state:
            best = max(state['fitness']) if state['fitness'] else 0
            mean = sum(state['fitness'])/len(state['fitness']) if state['fitness'] else 0
            self.chart.add_point(best, mean)
