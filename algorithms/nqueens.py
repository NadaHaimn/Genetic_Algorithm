import random
from .base import GeneticAlgorithmBase


class NQueensGA(GeneticAlgorithmBase):
    def __init__(self, n=8, population_size=200, generations=500, mutation_rate=0.05):
        super().__init__(population_size, generations, mutation_rate)
        self.n = n

    def create_individual(self):
        arr = list(range(self.n))
        random.shuffle(arr)
        return arr

    def create_population(self):
        return [self.create_individual() for _ in range(self.population_size)]

    def fitness(self, individual):
        conflicts = 0
        for i in range(self.n):
            for j in range(i+1, self.n):
                if abs(individual[i]-individual[j]) == abs(i-j):
                    conflicts += 1
        return -conflicts

    def run(self):
        pop = self.create_population()
        for g in range(self.generations):
            fits = [self.fitness(p) for p in pop]
            best_idx = max(range(len(pop)), key=lambda i: fits[i])
            yield {'generation': g, 'population': pop.copy(), 'fitness': fits.copy(), 'best': (pop[best_idx], fits[best_idx])}
            # selection + crossover
            new_pop = []
            while len(new_pop) < self.population_size:
                a,b = random.sample(pop,2)
                point = random.randint(1,self.n-1)
                child = a[:point] + [x for x in b if x not in a[:point]]
                if random.random() < self.mutation_rate:
                    i,j = random.sample(range(self.n),2)
                    child[i],child[j] = child[j],child[i]
                new_pop.append(child)
            pop = new_pop
        yield {'generation': self.generations, 'population': pop, 'fitness': [self.fitness(p) for p in pop]}
