from ui.page_base import PageBase
from algorithms.pso import PSO
from visualizations.pso_view import PSOView


class PSOPage(PageBase):
    problem_title = 'Particle Swarm Optimization'
    problem_description = 'Move the search bounds, swarm size, and velocity clamp to reshape the optimizer.'

    def __init__(self):
        super().__init__()
        self.parameter_panel.set_fields(self.parameter_schema())
        self.rebuild_problem()

    def parameter_schema(self):
        return [
            {'name': 'dimensions', 'label': 'Dimensions', 'type': 'int', 'default': 2, 'min': 2, 'max': 10},
            {'name': 'population', 'label': 'Population', 'type': 'int', 'default': 40, 'min': 4, 'max': 500},
            {'name': 'max_iter', 'label': 'Iterations', 'type': 'int', 'default': 200, 'min': 1, 'max': 5000},
            {'name': 'min_bound', 'label': 'Min bound', 'type': 'float', 'default': -5.0, 'min': -100.0, 'max': 0.0, 'step': 0.5, 'decimals': 2},
            {'name': 'max_bound', 'label': 'Max bound', 'type': 'float', 'default': 5.0, 'min': 0.0, 'max': 100.0, 'step': 0.5, 'decimals': 2},
            {'name': 'w', 'label': 'Inertia (w)', 'type': 'float', 'default': 0.7, 'min': 0.0, 'max': 2.0, 'step': 0.05, 'decimals': 2},
            {'name': 'c1', 'label': 'Cognitive (c1)', 'type': 'float', 'default': 1.5, 'min': 0.0, 'max': 4.0, 'step': 0.05, 'decimals': 2},
            {'name': 'c2', 'label': 'Social (c2)', 'type': 'float', 'default': 1.5, 'min': 0.0, 'max': 4.0, 'step': 0.05, 'decimals': 2},
            {'name': 'v_max', 'label': 'Velocity clamp', 'type': 'float', 'default': 0.5, 'min': 0.01, 'max': 10.0, 'step': 0.05, 'decimals': 2},
        ]

    def build_problem(self, params):
        lower, upper = sorted([float(params['min_bound']), float(params['max_bound'])])
        if lower == upper:
            upper = lower + 1.0
        self.pso = PSO(dimensions=params['dimensions'], population=params['population'], max_iter=params['max_iter'], min_bound=lower, max_bound=upper, w=params['w'], c1=params['c1'], c2=params['c2'], v_max=params['v_max'])
        return self.pso

    def create_problem_view(self, params):
        return PSOView(bounds=(self.pso.min_bound, self.pso.max_bound))

    def update_visualization(self, state: dict):
        if 'swarm' in state:
            self.current_view.update_swarm(state['swarm'])
        if 'history' in state and state['history']:
            self.chart.add_point(state['history'][-1], None)
