import random
import numpy as np
from .base import GeneticAlgorithmBase


class TSPGA(GeneticAlgorithmBase):
    def __init__(self, coords, labels=None, population_size=50, generations=200, mutation_rate=0.1):
        super().__init__(population_size, generations, mutation_rate)
        self.coords = np.array(coords)
        self.n = len(coords)
        self.labels = labels or list(range(self.n))

    def cost(self, perm):
        total = 0
        for i in range(self.n):
            a = self.coords[perm[i]]
            b = self.coords[perm[(i+1)%self.n]]
            total += np.linalg.norm(a-b)
        return total

    def create_population(self):
        pop = []
        base = list(range(self.n))
        for _ in range(self.population_size):
            p = base[:]
            random.shuffle(p)
            pop.append(p)
        return pop

    def run(self):
        pop = self.create_population()
        for g in range(self.generations):
            costs = [self.cost(p) for p in pop]
            best_idx = min(range(len(pop)), key=lambda i: costs[i])
            yield {'generation': g, 'population': pop.copy(), 'costs': costs.copy(), 'best': (pop[best_idx], costs[best_idx])}
            # selection (tournament)
            selected = []
            for _ in range(self.population_size):
                idx = random.sample(range(self.population_size), 3)
                best = min(idx, key=lambda i: costs[i])
                selected.append(pop[best])
            # order crossover
            new_pop = []
            for i in range(0, self.population_size, 2):
                p1 = selected[i]
                p2 = selected[(i+1)%self.population_size]
                a, b = sorted(random.sample(range(self.n), 2))
                child = [None]*self.n
                child[a:b] = p1[a:b]
                fill = [c for c in p2 if c not in child]
                j = 0
                for k in range(self.n):
                    if child[k] is None:
                        child[k] = fill[j]; j+=1
                # mutation
                if random.random() < self.mutation_rate:
                    i1,i2 = random.sample(range(self.n),2)
                    child[i1],child[i2] = child[i2],child[i1]
                new_pop.append(child)
            pop = new_pop
        yield {'generation': self.generations, 'population': pop, 'costs': [self.cost(p) for p in pop]}
