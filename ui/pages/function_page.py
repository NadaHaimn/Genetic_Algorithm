from ui.page_base import PageBase
from algorithms.function_optimization import FunctionOptimization
from visualizations.function_view import FunctionView


class FunctionPage(PageBase):
    problem_title = 'Function Optimization'
    problem_description = 'Move the search window and generation count to reshape the function landscape in real time.'

    def __init__(self):
        super().__init__()
        self.parameter_panel.set_fields(self.parameter_schema())
        self.rebuild_problem()

    def parameter_schema(self):
        return [
            {'name': 'lower_bound', 'label': 'Lower bound', 'type': 'float', 'default': -1.0, 'min': -100.0, 'max': 100.0, 'step': 0.1, 'decimals': 2},
            {'name': 'upper_bound', 'label': 'Upper bound', 'type': 'float', 'default': 2.0, 'min': -100.0, 'max': 100.0, 'step': 0.1, 'decimals': 2},
            {'name': 'population_size', 'label': 'Population size', 'type': 'int', 'default': 40, 'min': 4, 'max': 500},
            {'name': 'generations', 'label': 'Generations', 'type': 'int', 'default': 200, 'min': 1, 'max': 2000},
        ]

    def build_problem(self, params):
        lower, upper = sorted([float(params['lower_bound']), float(params['upper_bound'])])
        if lower == upper:
            upper = lower + 1.0
        self.ga = FunctionOptimization(bounds=(lower, upper), pop=params['population_size'], generations=params['generations'])
        return self.ga

    def create_problem_view(self, params):
        lower, upper = sorted([float(params['lower_bound']), float(params['upper_bound'])])
        if lower == upper:
            upper = lower + 1.0
        return FunctionView(self.ga.func, bounds=(lower, upper))

    def update_visualization(self, state: dict):
        if 'population' in state:
            self.current_view.update_population(state['population'])
        if 'fitness' in state:
            best = max(state['fitness']) if len(state['fitness'])>0 else 0
            mean = sum(state['fitness'])/len(state['fitness']) if len(state['fitness'])>0 else 0
            self.chart.add_point(best, mean)
