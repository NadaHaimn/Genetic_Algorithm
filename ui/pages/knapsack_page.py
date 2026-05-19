from ui.page_base import PageBase
from algorithms.knapsack import KnapsackGA
from visualizations.knapsack_view import KnapsackView


class KnapsackPage(PageBase):
    problem_title = 'Knapsack Optimization'
    problem_description = 'Change the item lists, capacity, and genetic settings to explore different trade-offs.'

    def __init__(self):
        super().__init__()
        self.parameter_panel.set_fields(self.parameter_schema())
        self.rebuild_problem()

    def parameter_schema(self):
        return [
            {'name': 'items', 'label': 'Items', 'type': 'literal', 'default': [f'Item{i}' for i in range(8)], 'height': 90},
            {'name': 'values', 'label': 'Values', 'type': 'literal', 'default': [10, 8, 15, 7, 6, 18, 3, 12], 'height': 90},
            {'name': 'weights', 'label': 'Weights', 'type': 'literal', 'default': [4, 3, 7, 2, 1, 8, 1, 5], 'height': 90},
            {'name': 'capacity', 'label': 'Capacity', 'type': 'int', 'default': 15, 'min': 1, 'max': 999},
            {'name': 'population_size', 'label': 'Population size', 'type': 'int', 'default': 40, 'min': 4, 'max': 500},
            {'name': 'generations', 'label': 'Generations', 'type': 'int', 'default': 200, 'min': 1, 'max': 2000},
            {'name': 'mutation_rate', 'label': 'Mutation rate', 'type': 'float', 'default': 0.05, 'min': 0.0, 'max': 1.0, 'step': 0.01, 'decimals': 3},
        ]

    def build_problem(self, params):
        items = list(params['items'])
        values = list(params['values'])
        weights = list(params['weights'])
        if not (len(items) == len(values) == len(weights)):
            raise ValueError('Items, values, and weights must have the same length')
        self.ga = KnapsackGA(items, values, weights, params['capacity'], population_size=params['population_size'], generations=params['generations'], mutation_rate=params['mutation_rate'])
        return self.ga

    def create_problem_view(self, params):
        items = list(params['items'])
        values = list(params['values'])
        weights = list(params['weights'])
        return KnapsackView(items, values, weights, params['capacity'])

    def update_visualization(self, state: dict):
        if 'best' in state:
            chrom = state['best'][0]
            self.current_view.update(chrom)
        if 'fitness' in state:
            best = max(state['fitness']) if state['fitness'] else 0
            mean = sum(state['fitness'])/len(state['fitness']) if state['fitness'] else 0
            self.chart.add_point(best, mean)
