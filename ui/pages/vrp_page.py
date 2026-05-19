from ui.page_base import PageBase
from algorithms.vrp import VRPGA
from visualizations.vrp_view import VRPView
import math


class VRPPage(PageBase):
    problem_title = 'Vehicle Routing Problem'
    problem_description = 'Edit depot, customer points, and fleet size to rebuild the routing problem.'

    def __init__(self):
        super().__init__()
        self.parameter_panel.set_fields(self.parameter_schema())
        self.rebuild_problem()

    def parameter_schema(self):
        default_points = [(float(i % 5), float(i // 5)) for i in range(10)]
        return [
            {'name': 'depot', 'label': 'Depot', 'type': 'literal', 'default': (2.5, 2.5), 'height': 70},
            {'name': 'customers', 'label': 'Customer points', 'type': 'literal', 'default': default_points, 'height': 110},
            {'name': 'num_vehicles', 'label': 'Vehicles', 'type': 'int', 'default': 3, 'min': 1, 'max': 20},
            {'name': 'population_size', 'label': 'Population size', 'type': 'int', 'default': 40, 'min': 4, 'max': 500},
            {'name': 'generations', 'label': 'Generations', 'type': 'int', 'default': 200, 'min': 1, 'max': 5000},
            {'name': 'mutation_rate', 'label': 'Mutation rate', 'type': 'float', 'default': 0.1, 'min': 0.0, 'max': 1.0, 'step': 0.01, 'decimals': 3},
        ]

    def build_problem(self, params):
        depot = tuple(params['depot'])
        customer_points = [tuple(point) for point in params['customers']]
        if len(customer_points) < 2:
            raise ValueError('VRP requires at least 2 customers')
        customers = {i: point for i, point in enumerate(customer_points)}
        self.ga = VRPGA(depot, customers, num_vehicles=params['num_vehicles'], population_size=params['population_size'], generations=params['generations'], mutation_rate=params['mutation_rate'])
        return self.ga

    def create_problem_view(self, params):
        depot = tuple(params['depot'])
        customer_points = [tuple(point) for point in params['customers']]
        customers = {i: point for i, point in enumerate(customer_points)}
        return VRPView(depot, customers)

    def update_visualization(self, state: dict):
        if 'best' in state:
            best = state['best'][0]
            routes = self.ga.decode_routes(best)
            self.current_view.draw_routes(routes)
        if 'costs' in state:
            best = min(state['costs']) if state['costs'] else 0
            mean = sum(state['costs'])/len(state['costs']) if state['costs'] else 0
            self.chart.add_point(best, mean)
