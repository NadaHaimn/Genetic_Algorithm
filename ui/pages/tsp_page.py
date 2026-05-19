from ui.page_base import PageBase
from algorithms.tsp import TSPGA
from visualizations.tsp_scene import TSPView


class TSPPage(PageBase):
    problem_title = 'Traveling Salesperson'
    problem_description = 'Edit coordinates, population size, and generations to redraw the route search.'

    def __init__(self):
        super().__init__()
        self.parameter_panel.set_fields(self.parameter_schema())
        self.rebuild_problem()

    def parameter_schema(self):
        return [
            {'name': 'coords', 'label': 'City coordinates', 'type': 'literal', 'default': [(0.2, 0.6), (0.8, 0.9), (1.5, 0.4), (2.2, 1.4), (2.9, 0.8), (3.5, 1.9), (0.4, 2.4), (1.2, 2.8), (2.0, 2.2), (3.1, 2.6)], 'height': 110},
            {'name': 'population_size', 'label': 'Population size', 'type': 'int', 'default': 60, 'min': 4, 'max': 500},
            {'name': 'generations', 'label': 'Generations', 'type': 'int', 'default': 400, 'min': 1, 'max': 5000},
            {'name': 'mutation_rate', 'label': 'Mutation rate', 'type': 'float', 'default': 0.1, 'min': 0.0, 'max': 1.0, 'step': 0.01, 'decimals': 3},
        ]

    def build_problem(self, params):
        coords = [tuple(point) for point in params['coords']]
        if len(coords) < 3:
            raise ValueError('TSP requires at least 3 cities')
        self.ga = TSPGA(coords, population_size=params['population_size'], generations=params['generations'], mutation_rate=params['mutation_rate'])
        return self.ga

    def create_problem_view(self, params):
        coords = [tuple(point) for point in params['coords']]
        return TSPView(coords)

    def update_visualization(self, state: dict):
        if 'best' in state:
            perm = state['best'][0]
            self.current_view.draw_route(perm)
        if 'costs' in state:
            best = min(state['costs']) if state['costs'] else 0
            mean = sum(state['costs'])/len(state['costs']) if state['costs'] else 0
            self.chart.add_point(best, mean)
