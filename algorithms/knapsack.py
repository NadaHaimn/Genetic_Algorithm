import random
from .base import GeneticAlgorithmBase


class KnapsackGA(GeneticAlgorithmBase):
    def __init__(self, items, values, weights, capacity, population_size=50, generations=100, mutation_rate=0.05):
        super().__init__(population_size, generations, mutation_rate)
        self.items = items
        self.values = values
        self.weights = weights
        self.capacity = capacity
        self.num_items = len(items)

    def fitness(self, chromosome):
        total_value = 0
        total_weight = 0
        for i, bit in enumerate(chromosome):
            if bit:
                total_value += self.values[i]
                total_weight += self.weights[i]
        if total_weight > self.capacity:
            return 0
        return total_value

    def create_population(self):
        return [[random.randint(0, 1) for _ in range(self.num_items)] for _ in range(self.population_size)]

    def run(self):
        pop = self.create_population()
        for g in range(self.generations):
            fitnesses = [self.fitness(ch) for ch in pop]
            best_idx = max(range(len(pop)), key=lambda i: fitnesses[i])
            yield {'generation': g, 'population': pop.copy(), 'fitness': fitnesses.copy(), 'best': (pop[best_idx], fitnesses[best_idx])}
            # selection
            total = sum(fitnesses)
            if total == 0:
                pop = self.create_population()
                continue
            probs = [f / total for f in fitnesses]
            new_pop = []
            for _ in range(self.population_size // 2):
                p1 = random.choices(pop, probs)[0]
                p2 = random.choices(pop, probs)[0]
                # one-point crossover
                point = random.randint(1, self.num_items - 1)
                child1 = p1[:point] + p2[point:]
                child2 = p2[:point] + p1[point:]
                # mutation
                def mutate(ch):
                    for i in range(self.num_items):
                        if random.random() < self.mutation_rate:
                            ch[i] = 1 - ch[i]
                    return ch
                new_pop.append(mutate(child1[:]))
                new_pop.append(mutate(child2[:]))
            pop = new_pop
        yield {'generation': self.generations, 'population': pop, 'fitness': [self.fitness(ch) for ch in pop]}
