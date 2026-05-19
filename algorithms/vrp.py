import random
import math
from .base import GeneticAlgorithmBase


class VRPGA(GeneticAlgorithmBase):
    def __init__(self, depot, customers, num_vehicles=2, population_size=40, generations=100, mutation_rate=0.1):
        super().__init__(population_size, generations, mutation_rate)
        self.depot = depot
        self.customers = customers  # dict id->(x,y)
        self.ids = list(customers.keys())
        self.num_vehicles = num_vehicles

    def distance(self, a, b):
        return math.hypot(a[0]-b[0], a[1]-b[1])

    def decode_routes(self, chromosome):
        routes = [[] for _ in range(self.num_vehicles)]
        for i, cid in enumerate(chromosome):
            routes[i % self.num_vehicles].append(cid)
        return routes

    def cost(self, chrom):
        routes = self.decode_routes(chrom)
        total = 0
        for r in routes:
            prev = self.depot
            for cid in r:
                total += self.distance(prev, self.customers[cid])
                prev = self.customers[cid]
            total += self.distance(prev, self.depot)
        return total

    def create_population(self):
        pop = []
        for _ in range(self.population_size):
            chrom = self.ids[:]
            random.shuffle(chrom)
            pop.append(chrom)
        return pop

    def run(self):
        pop = self.create_population()
        for g in range(self.generations):
            costs = [self.cost(p) for p in pop]
            best_idx = min(range(len(pop)), key=lambda i: costs[i])
            yield {'generation': g, 'population': pop.copy(), 'costs': costs.copy(), 'best': (pop[best_idx], costs[best_idx])}
            # simple elitism + crossover
            selected = sorted(range(len(pop)), key=lambda i: costs[i])[:max(2, self.population_size//5)]
            new_pop = [pop[i] for i in selected]
            while len(new_pop) < self.population_size:
                a,b = random.sample(pop,2)
                cut1,cut2 = sorted(random.sample(range(len(a)),2))
                child = a[:cut1] + [x for x in b if x not in a[:cut1]]
                if random.random() < self.mutation_rate:
                    i,j = random.sample(range(len(child)),2)
                    child[i],child[j] = child[j],child[i]
                new_pop.append(child)
            pop = new_pop
        yield {'generation': self.generations, 'population': pop, 'costs': [self.cost(p) for p in pop]}
