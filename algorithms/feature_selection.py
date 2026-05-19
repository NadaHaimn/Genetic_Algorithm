import random
import numpy as np
from .base import GeneticAlgorithmBase
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, r2_score


class FeatureSelectionGA(GeneticAlgorithmBase):
    def __init__(self, X, y, model, task='classification', population_size=20, generations=30, mutation_rate=0.2, test_size=0.3):
        super().__init__(population_size, generations, mutation_rate)
        self.X = X
        self.y = y
        self.model = model
        self.task = task
        self.test_size = test_size
        self.num_features = X.shape[1]
        self.X_train, self.X_test, self.y_train, self.y_test = train_test_split(X, y, test_size=self.test_size)

    def create_individual(self):
        return [random.randint(0,1) for _ in range(self.num_features)]

    def create_population(self):
        return [self.create_individual() for _ in range(self.population_size)]

    def fitness(self, individual):
        if sum(individual) == 0:
            return -1
        idx = [i for i,b in enumerate(individual) if b]
        model = self.model
        model.fit(self.X_train[:, idx], self.y_train)
        preds = model.predict(self.X_test[:, idx])
        if self.task == 'classification':
            return accuracy_score(self.y_test, preds)
        else:
            return r2_score(self.y_test, preds)

    def run(self):
        pop = self.create_population()
        for g in range(self.generations):
            fits = [self.fitness(p) for p in pop]
            best_idx = max(range(len(pop)), key=lambda i: fits[i])
            yield {'generation': g, 'population': pop.copy(), 'fitness': fits.copy(), 'best': (pop[best_idx], fits[best_idx])}
            new_pop = []
            while len(new_pop) < self.population_size:
                a,b = random.sample(pop,2)
                point = random.randint(1, self.num_features-1)
                child = a[:point] + b[point:]
                if random.random() < self.mutation_rate:
                    i = random.randrange(self.num_features)
                    child[i] = 1 - child[i]
                new_pop.append(child)
            pop = new_pop
        yield {'generation': self.generations, 'population': pop, 'fitness': [self.fitness(p) for p in pop]}
