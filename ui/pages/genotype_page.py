from ui.page_base import PageBase
from algorithms.genotype import GenotypePhenotype
from visualizations.genotype_view import GenotypeView


class GenotypePage(PageBase):
    problem_title = 'Genotype / Phenotype'
    problem_description = 'Adjust bit length, search range, and mutation settings to see the encoding evolve.'

    def __init__(self):
        super().__init__()
        self.parameter_panel.set_fields(self.parameter_schema())
        self.rebuild_problem()

    def parameter_schema(self):
        return [
            {'name': 'bits', 'label': 'Bits', 'type': 'int', 'default': 12, 'min': 4, 'max': 64},
            {'name': 'population_size', 'label': 'Population size', 'type': 'int', 'default': 40, 'min': 4, 'max': 500},
            {'name': 'generations', 'label': 'Generations', 'type': 'int', 'default': 200, 'min': 1, 'max': 2000},
            {'name': 'mutation_rate', 'label': 'Mutation rate', 'type': 'float', 'default': 0.1, 'min': 0.0, 'max': 1.0, 'step': 0.01, 'decimals': 3},
            {'name': 'a', 'label': 'Lower bound', 'type': 'float', 'default': 0.0, 'min': -1000.0, 'max': 1000.0, 'step': 0.5, 'decimals': 2},
            {'name': 'b', 'label': 'Upper bound', 'type': 'float', 'default': 10.0, 'min': -1000.0, 'max': 1000.0, 'step': 0.5, 'decimals': 2},
        ]

    def build_problem(self, params):
        self.ga = GenotypePhenotype(bits=params['bits'], population_size=params['population_size'], generations=params['generations'], mutation_rate=params['mutation_rate'], a=params['a'], b=params['b'])
        return self.ga

    def create_problem_view(self, params):
        return GenotypeView()

    def update_visualization(self, state: dict):
        if 'best' in state:
            geno = state['best'][0]
            self.current_view.update(geno)
        if 'fitness' in state:
            best = max(state['fitness']) if state['fitness'] else 0
            mean = sum(state['fitness'])/len(state['fitness']) if state['fitness'] else 0
            self.chart.add_point(best, mean)
