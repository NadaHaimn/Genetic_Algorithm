import random


class GeneticAlgorithmBase:
    def __init__(self, population_size=30, generations=100, mutation_rate=0.05):
        self.population_size = population_size
        self.generations = generations
        self.mutation_rate = mutation_rate
        self.history = []

    def run(self):
        raise NotImplementedError()
