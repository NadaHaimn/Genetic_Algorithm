import random
import numpy as np
from .base import GeneticAlgorithmBase


class NurseSchedulingGA(GeneticAlgorithmBase):
    def __init__(self, num_nurses=6, days=7, shifts=[0,1,2,3], max_shifts=5, population_size=50, generations=200, mutation_rate=0.2):
        super().__init__(population_size, generations, mutation_rate)
        self.num_nurses = num_nurses
        self.days = days
        self.shifts = shifts
        self.max_shifts = max_shifts

    def create_individual(self):
        return np.random.choice(self.shifts, size=(self.num_nurses, self.days)).tolist()

    def create_population(self):
        return [self.create_individual() for _ in range(self.population_size)]

    def fitness(self, individual):
        penalty = 0
        arr = np.array(individual)
        for nurse in arr:
            work_days = np.count_nonzero(nurse)
            if work_days > self.max_shifts:
                penalty += (work_days - self.max_shifts)
        for d in range(self.days):
            day = arr[:, d]
            if 1 not in day: penalty += 2
            if 2 not in day: penalty += 2
        return -penalty

    def run(self):
        pop = self.create_population()
        for g in range(self.generations):
            fits = [self.fitness(p) for p in pop]
            best_idx = max(range(len(pop)), key=lambda i: fits[i])
            yield {'generation': g, 'population': pop.copy(), 'fitness': fits.copy(), 'best': (pop[best_idx], fits[best_idx])}
            new_pop = []
            while len(new_pop) < self.population_size:
                a,b = random.sample(pop,2)
                point = random.randint(1, self.days-1)
                child = [row[:point]+row[point:] for row, row in zip(a,b)]
                # flatten mutate
                if random.random() < self.mutation_rate:
                    i = random.randrange(self.num_nurses)
                    j = random.randrange(self.days)
                    child[i][j] = random.choice(self.shifts)
                new_pop.append(child)
            pop = new_pop
        yield {'generation': self.generations, 'population': pop, 'fitness': [self.fitness(p) for p in pop]}
