import numpy as np
from .base import GeneticAlgorithmBase


class FunctionOptimization(GeneticAlgorithmBase):
    def __init__(self, func=None, bounds=(-1.0, 2.0), pop=40, generations=200):
        super().__init__(population_size=pop, generations=generations)
        self.func = func or (lambda x: x * np.sin(10 * np.pi * x) + 1)
        self.bounds = bounds
        self.population = np.random.uniform(bounds[0], bounds[1], self.population_size)

    def evaluate(self, pop):
        return self.func(pop)

    def run(self):
        pop = self.population
        for g in range(self.generations):
            fitness = self.evaluate(pop)
            best_idx = np.argmax(fitness)
            state = {
                'generation': g,
                'population': pop.copy(),
                'fitness': fitness.copy(),
                'best': (pop[best_idx], fitness[best_idx])
            }
            yield state
            # selection (tournament)
            selected = []
            for _ in range(self.population_size):
                idx = np.random.choice(self.population_size, 3, replace=False)
                best = idx[np.argmax(fitness[idx])]
                selected.append(pop[best])
            selected = np.array(selected)
            # crossover
            offspring = []
            np.random.shuffle(selected)
            for i in range(0, self.population_size, 2):
                if i + 1 >= self.population_size:
                    offspring.append(selected[i])
                    break
                alpha = np.random.rand()
                p1, p2 = selected[i], selected[i + 1]
                c1 = alpha * p1 + (1 - alpha) * p2
                c2 = alpha * p2 + (1 - alpha) * p1
                offspring.extend([c1, c2])
            pop = np.array([np.clip(x + np.random.normal(0, 0.05), self.bounds[0], self.bounds[1]) for x in offspring])
        yield {'generation': self.generations, 'population': pop, 'fitness': self.evaluate(pop)}
