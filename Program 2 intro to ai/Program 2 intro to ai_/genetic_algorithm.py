"""
Genetic Algorithm implementation for SLA scheduling
Handles population initialization, selection, crossover, and mutation
"""

import random
from config import Config
from fitness_evaluator import FitnessEvaluator
import numpy as np


class GeneticAlgorithm:
    """Main genetic algorithm for schedule optimization"""
    
    def __init__(self, config):
        self.config = config
        self.fitness_evaluator = FitnessEvaluator(config)
        self.mutation_rate = config.INITIAL_MUTATION_RATE
        self.population = []
        self.fitness_scores = []
    
    def run(self):
        """
        Run the genetic algorithm
        
        Returns:
            tuple: (best_schedule, fitness_history)
        """
        # Initialize population
        self._initialize_population()
        
        fitness_history = []
        generation = 0
        improvement_threshold = self.config.IMPROVEMENT_THRESHOLD
        
        print(f"\nInitial population fitness stats:")
        self._print_generation_stats(generation, fitness_history)
        
        while True:
            generation += 1
            
            # Evaluate fitness
            self._evaluate_population()
            
            # Record metrics
            prev_avg = fitness_history[-1]['average'] if fitness_history else None
            gen_metrics = self._get_generation_metrics(prev_avg)
            fitness_history.append(gen_metrics)
            
            # Print progress
            if generation % 10 == 0 or generation < 5:
                print(f"Generation {generation}: Best={gen_metrics['best']:.4f}, "
                      f"Avg={gen_metrics['average']:.4f}, "
                      f"Improvement={gen_metrics['improvement']:.2f}%, "
                      f"MR={self.mutation_rate:.6f}")
            
            # Check termination conditions
            if generation >= self.config.MIN_GENERATIONS:
                if gen_metrics['improvement'] < improvement_threshold * 100:
                    # Improvement is less than 1%
                    print(f"\nConverged after {generation} generations")
                    print(f"Improvement rate: {gen_metrics['improvement']:.2f}% (< {improvement_threshold*100}%)")
                    break
                elif generation % 50 == 0:
                    # Adjust mutation rate periodically
                    self._adjust_mutation_rate()
            
            # Selection, crossover, and mutation
            new_population = self._selection_and_reproduction()
            self._mutate_population(new_population)
            
            # Elitism: keep best from previous generation
            best_idx = self.fitness_scores.index(max(self.fitness_scores))
            self.population = [self.population[best_idx]] + new_population[:-1]
        
        # Return best schedule and history
        best_idx = self.fitness_scores.index(max(self.fitness_scores))
        best_schedule = self.population[best_idx]
        
        return best_schedule, fitness_history
    
    def _initialize_population(self):
        """Initialize population with random valid schedules"""
        self.population = []
        
        for _ in range(self.config.POPULATION_SIZE):
            schedule = self._create_random_schedule()
            self.population.append(schedule)
    
    def _create_random_schedule(self):
        """Create a single random schedule"""
        schedule = {}
        
        for activity_name in self.config.get_activity_names():
            schedule[activity_name] = {
                'time': random.choice(self.config.TIMES),
                'room': random.choice(self.config.get_room_names()),
                'facilitator': random.choice(self.config.FACILITATORS)
            }
        
        return schedule
    
    def _evaluate_population(self):
        """Evaluate fitness of entire population"""
        self.fitness_scores = []
        
        for schedule in self.population:
            fitness = self.fitness_evaluator.evaluate_schedule(schedule)
            self.fitness_scores.append(fitness)
    
    def _get_generation_metrics(self, prev_avg=None):
        """Calculate metrics for current generation"""
        if not self.fitness_scores:
            return {
                'best': 0, 'average': 0, 'worst': 0, 'improvement': 0
            }
    
        best = max(self.fitness_scores)
        average = sum(self.fitness_scores) / len(self.fitness_scores)
        worst = min(self.fitness_scores)
    
        #Improvement = % change in AVERAGE fitness from previous generation
        if prev_avg is not None and prev_avg != 0:
            improvement = abs(average - prev_avg) / abs(prev_avg) * 100
        else:
            improvement = 100.0  # no prev gen yet, don't terminate
        
        return {
            'best': best,
            'average': average,
            'worst': worst,
            'improvement': improvement
        }
    
    
    def _print_generation_stats(self, generation, fitness_history):
        """Print statistics for a generation"""
        if fitness_history:
            metrics = fitness_history[-1]
        else:
            self._evaluate_population()
            metrics = self._get_generation_metrics()
        
        print(f"Generation {generation}: Best={metrics['best']:.4f}, "
              f"Avg={metrics['average']:.4f}, Worst={metrics['worst']:.4f}")
    
    def _selection_and_reproduction(self):
        """
        Selection and reproduction using softmax normalization
        
        Returns:
            list: New population via reproduction
        """
        # Normalize fitness scores with softmax
        probabilities = self._softmax(self.fitness_scores)
        
        new_population = []
        population_size = len(self.population)
        
        # Generate offspring population
        for _ in range(population_size):
            # Select two parents
            parent1_idx = np.random.choice(
                len(self.population), 
                p=probabilities
            )
            parent2_idx = np.random.choice(
                len(self.population), 
                p=probabilities
            )
            
            # Create offspring via crossover
            offspring = self._crossover(
                self.population[parent1_idx],
                self.population[parent2_idx]
            )
            
            new_population.append(offspring)
        
        return new_population
    
    def _softmax(self, scores):
        """Apply softmax normalization to fitness scores"""
        # Shift scores to prevent overflow (subtract min)
        min_score = min(scores)
        shifted = [s - min_score for s in scores]
        
        # Apply exponential
        exp_scores = [np.exp(s) for s in shifted]
        sum_exp = sum(exp_scores)
        
        # Normalize
        probabilities = [e / sum_exp for e in exp_scores]
        
        return probabilities
    
    def _crossover(self, parent1, parent2):
        """
        Crossover two parents to create offspring
        Uses uniform crossover: each gene randomly from either parent
        """
        offspring = {}
        
        for activity_name in self.config.get_activity_names():
            if random.random() < 0.5:
                # Take from parent1
                offspring[activity_name] = parent1[activity_name].copy()
            else:
                # Take from parent2
                offspring[activity_name] = parent2[activity_name].copy()
        
        return offspring
    
    def _mutate_population(self, population):
        """Apply mutation to entire population"""
        for schedule in population:
            self._mutate_schedule(schedule)
    
    def _mutate_schedule(self, schedule):
        """Mutate a single schedule"""
        for activity_name in self.config.get_activity_names():
            if random.random() < self.mutation_rate:
                # Mutate this activity
                gene_to_mutate = random.choice(['time', 'room', 'facilitator'])
                
                if gene_to_mutate == 'time':
                    schedule[activity_name]['time'] = random.choice(self.config.TIMES)
                elif gene_to_mutate == 'room':
                    schedule[activity_name]['room'] = random.choice(
                        self.config.get_room_names()
                    )
                elif gene_to_mutate == 'facilitator':
                    schedule[activity_name]['facilitator'] = random.choice(
                        self.config.FACILITATORS
                    )
    
    def _adjust_mutation_rate(self):
        """Adjust mutation rate (reduce by half)"""
        old_rate = self.mutation_rate
        self.mutation_rate /= 2
        print(f"\nAdjusting mutation rate: {old_rate:.6f} -> {self.mutation_rate:.6f}")
