from ui.page_base import PageBase
from algorithms.graph_coloring import GraphColoringGA
from visualizations.graph_view import GraphView
import networkx as nx


class GraphPage(PageBase):
    problem_title = 'Graph Coloring'
    problem_description = 'Tweak graph density, color count, and generations to see conflict reduction live.'

    def __init__(self):
        super().__init__()
        self.parameter_panel.set_fields(self.parameter_schema())
        self.rebuild_problem()

    def parameter_schema(self):
        return [
            {'name': 'num_nodes', 'label': 'Nodes', 'type': 'int', 'default': 10, 'min': 3, 'max': 100},
            {'name': 'edge_probability', 'label': 'Edge probability', 'type': 'float', 'default': 0.25, 'min': 0.0, 'max': 1.0, 'step': 0.01, 'decimals': 2},
            {'name': 'num_colors', 'label': 'Colors', 'type': 'int', 'default': 4, 'min': 2, 'max': 12},
            {'name': 'population_size', 'label': 'Population size', 'type': 'int', 'default': 40, 'min': 4, 'max': 500},
            {'name': 'generations', 'label': 'Generations', 'type': 'int', 'default': 200, 'min': 1, 'max': 5000},
            {'name': 'mutation_rate', 'label': 'Mutation rate', 'type': 'float', 'default': 0.2, 'min': 0.0, 'max': 1.0, 'step': 0.01, 'decimals': 3},
            {'name': 'seed', 'label': 'Seed', 'type': 'int', 'default': 42, 'min': 0, 'max': 999999},
        ]

    def build_problem(self, params):
        G = nx.erdos_renyi_graph(params['num_nodes'], params['edge_probability'], seed=params['seed'])
        self.ga = GraphColoringGA(G, num_colors=params['num_colors'], population_size=params['population_size'], generations=params['generations'], mutation_rate=params['mutation_rate'])
        self.graph = G
        return self.ga

    def create_problem_view(self, params):
        return GraphView(self.graph)

    def update_visualization(self, state: dict):
        if 'best' in state:
            mask = state['best'][0]
            colors = ['#60a5fa' if c==0 else '#10b981' if c==1 else '#f97316' if c==2 else '#a78bfa' for c in mask]
            self.current_view.color_nodes(colors)
        if 'fitness' in state:
            best = max(state['fitness']) if state['fitness'] else 0
            mean = sum(state['fitness'])/len(state['fitness']) if state['fitness'] else 0
            self.chart.add_point(best, mean)
