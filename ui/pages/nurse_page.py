from ui.page_base import PageBase
from algorithms.nurse import NurseSchedulingGA
from visualizations.nurse_view import NurseScheduleView


class NursePage(PageBase):
    problem_title = 'Nurse Scheduling'
    problem_description = 'Change team size, schedule length, and mutation settings to rebalance the roster.'

    def __init__(self):
        super().__init__()
        self.parameter_panel.set_fields(self.parameter_schema())
        self.rebuild_problem()

    def parameter_schema(self):
        return [
            {'name': 'num_nurses', 'label': 'Nurses', 'type': 'int', 'default': 6, 'min': 2, 'max': 32},
            {'name': 'days', 'label': 'Days', 'type': 'int', 'default': 7, 'min': 1, 'max': 31},
            {'name': 'shifts', 'label': 'Shifts', 'type': 'literal', 'default': [0, 1, 2, 3], 'height': 70},
            {'name': 'max_shifts', 'label': 'Max shifts', 'type': 'int', 'default': 5, 'min': 1, 'max': 31},
            {'name': 'population_size', 'label': 'Population size', 'type': 'int', 'default': 40, 'min': 4, 'max': 500},
            {'name': 'generations', 'label': 'Generations', 'type': 'int', 'default': 200, 'min': 1, 'max': 5000},
            {'name': 'mutation_rate', 'label': 'Mutation rate', 'type': 'float', 'default': 0.2, 'min': 0.0, 'max': 1.0, 'step': 0.01, 'decimals': 3},
        ]

    def build_problem(self, params):
        shifts = list(params['shifts'])
        self.ga = NurseSchedulingGA(num_nurses=params['num_nurses'], days=params['days'], shifts=shifts, max_shifts=params['max_shifts'], population_size=params['population_size'], generations=params['generations'], mutation_rate=params['mutation_rate'])
        return self.ga

    def create_problem_view(self, params):
        return NurseScheduleView(num_nurses=params['num_nurses'], days=params['days'])

    def update_visualization(self, state: dict):
        if 'best' in state:
            schedule = state['best'][0]
            self.current_view.update(schedule)
        if 'fitness' in state:
            best = max(state['fitness']) if state['fitness'] else 0
            mean = sum(state['fitness'])/len(state['fitness']) if state['fitness'] else 0
            self.chart.add_point(best, mean)
