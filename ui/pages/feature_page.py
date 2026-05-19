from ui.page_base import PageBase
from algorithms.feature_selection import FeatureSelectionGA
from visualizations.feature_view import FeatureView
from sklearn.datasets import load_iris
from sklearn.datasets import load_wine, load_breast_cancer
from sklearn.ensemble import RandomForestClassifier


class FeaturePage(PageBase):
    problem_title = 'Feature Selection'
    problem_description = 'Choose a sample dataset, edit the search budget, and watch feature masks evolve.'

    def __init__(self):
        super().__init__()
        self.parameter_panel.set_fields(self.parameter_schema())
        self.rebuild_problem()

    def parameter_schema(self):
        return [
            {'name': 'dataset', 'label': 'Dataset', 'type': 'choice', 'options': [
                {'label': 'Iris', 'value': 'iris'},
                {'label': 'Wine', 'value': 'wine'},
                {'label': 'Breast cancer', 'value': 'breast_cancer'},
            ], 'default': 'iris'},
            {'name': 'n_estimators', 'label': 'Random forest trees', 'type': 'int', 'default': 20, 'min': 1, 'max': 500},
            {'name': 'population_size', 'label': 'Population size', 'type': 'int', 'default': 20, 'min': 4, 'max': 500},
            {'name': 'generations', 'label': 'Generations', 'type': 'int', 'default': 60, 'min': 1, 'max': 1000},
            {'name': 'mutation_rate', 'label': 'Mutation rate', 'type': 'float', 'default': 0.2, 'min': 0.0, 'max': 1.0, 'step': 0.01, 'decimals': 3},
            {'name': 'test_size', 'label': 'Test size', 'type': 'float', 'default': 0.3, 'min': 0.05, 'max': 0.9, 'step': 0.05, 'decimals': 2},
        ]

    def _load_dataset(self, name):
        if name == 'wine':
            return load_wine()
        elif name == 'breast_cancer':
            return load_breast_cancer()
        else:
            return load_iris()

    def build_problem(self, params):
        data = self._load_dataset(params['dataset'])
        model = RandomForestClassifier(n_estimators=params['n_estimators'], random_state=42)
        self.dataset = data
        self.ga = FeatureSelectionGA(data.data, data.target, model, task='classification', population_size=params['population_size'], generations=params['generations'], mutation_rate=params['mutation_rate'], test_size=params['test_size'])
        return self.ga

    def create_problem_view(self, params):
        return FeatureView(feature_names=self.dataset.feature_names)

    def update_visualization(self, state: dict):
        if 'best' in state:
            mask = state['best'][0]
            self.current_view.update(mask)
        if 'fitness' in state:
            best = max(state['fitness']) if state['fitness'] else 0
            mean = sum(state['fitness'])/len(state['fitness']) if state['fitness'] else 0
            self.chart.add_point(best, mean)
