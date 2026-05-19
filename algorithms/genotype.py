import random
from .base import GeneticAlgorithmBase


class GenotypePhenotype(GeneticAlgorithmBase):
    def __init__(self, bits=10, population_size=30, generations=50, mutation_rate=0.1, a=0, b=10):
        super().__init__(population_size, generations, mutation_rate)
        self.bits = bits
        self.a = a
        self.b = b

    def binary_to_real(self, genotype):
        integer = int(''.join(str(int(x)) for x in genotype), 2)
        return self.a + integer * (self.b - self.a) / (2**self.bits - 1)

    def create_population(self):
        return [[random.randint(0, 1) for _ in range(self.bits)] for _ in range(self.population_size)]

    def fitness(self, genotype):
        x = self.binary_to_real(genotype)
        return -(x**2)

    def run(self):
        pop = self.create_population()
        for g in range(self.generations):
            fits = [self.fitness(p) for p in pop]
            best_idx = max(range(len(pop)), key=lambda i: fits[i])
            yield {'generation': g, 'population': pop.copy(), 'fitness': fits.copy(), 'best': (pop[best_idx], fits[best_idx])}
            # simple tournament + crossover
            new_pop = []
            for _ in range(self.population_size // 2):
                a, b = random.sample(pop, 2)
                point = random.randint(1, self.bits - 1)
                c1 = a[:point] + b[point:]
                c2 = b[:point] + a[point:]
                # mutate
                def mutate(ch):
                    for i in range(self.bits):
                        if random.random() < self.mutation_rate:
                            ch[i] = 1 - ch[i]
                    return ch
                new_pop.extend([mutate(c1), mutate(c2)])
            pop = new_pop
        yield {'generation': self.generations, 'population': pop, 'fitness': [self.fitness(p) for p in pop]}
