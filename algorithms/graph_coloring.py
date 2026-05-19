import random
from .base import GeneticAlgorithmBase


class GraphColoringGA(GeneticAlgorithmBase):
    def __init__(self, graph, num_colors=3, population_size=40, generations=200, mutation_rate=0.2):
        super().__init__(population_size, generations, mutation_rate)
        self.G = graph
        self.num_nodes = self.G.number_of_nodes()
        self.num_colors = num_colors

    def create_individual(self):
        return [random.randint(0, self.num_colors-1) for _ in range(self.num_nodes)]

    def create_population(self):
        return [self.create_individual() for _ in range(self.population_size)]

    def fitness(self, individual):
        conflicts = 0
        for u, v in self.G.edges():
            if individual[u] == individual[v]:
                conflicts += 1
        return -conflicts

    def run(self):
        pop = self.create_population()
        for g in range(self.generations):
            fits = [self.fitness(p) for p in pop]
            best_idx = max(range(len(pop)), key=lambda i: fits[i])
            yield {'generation': g, 'population': pop.copy(), 'fitness': fits.copy(), 'best': (pop[best_idx], fits[best_idx])}
            new_pop = []
            while len(new_pop) < self.population_size:
                a,b = random.sample(pop,2)
                point = random.randint(1, self.num_nodes-1)
                child = a[:point] + b[point:]
                if random.random() < self.mutation_rate:
                    i = random.randrange(self.num_nodes)
                    child[i] = random.randrange(self.num_colors)
                new_pop.append(child)
            pop = new_pop
        yield {'generation': self.generations, 'population': pop, 'fitness': [self.fitness(p) for p in pop]}
