"""
Enhanced command-line interface with constraint violation tracking and logging
"""

import sys
from datetime import datetime
from chart_generator import ChartGenerator
from genetic_algorithm import GeneticAlgorithm
from config import Config
from output_manager import OutputManager
from utils import ConstraintValidator, ScheduleAnalyzer


class EnhancedCLI:
    """Enhanced CLI with detailed logging and constraint tracking"""
    
    def __init__(self, config):
        self.config = config
        self.output_manager = OutputManager()
        self.validator = ConstraintValidator(config)
        self.analyzer = ScheduleAnalyzer(config)
        self.log_file = "schedule_log.txt"
        self.constraint_log = "constraint_violations_log.txt"
        self.mutation_log = "mutation_rate_log.txt"
    
    def run(self):
        """Run the GA with enhanced tracking"""
        print("\n" + "="*80)
        print("SLA SCHEDULING - GENETIC ALGORITHM WITH ENHANCED LOGGING")
        print("="*80 + "\n")
        
        # Initialize GA
        ga = GeneticAlgorithm(self.config)
        
        print(f"Configuration:")
        print(f"  Population Size: {self.config.POPULATION_SIZE}")
        print(f"  Initial Mutation Rate: {self.config.INITIAL_MUTATION_RATE}")
        print(f"  Minimum Generations: {self.config.MIN_GENERATIONS}")
        print(f"  Improvement Threshold: {self.config.IMPROVEMENT_THRESHOLD*100}%")
        print("-" * 80 + "\n")
        
        # Initialize population
        ga._initialize_population()
        fitness_history = []
        constraint_history = []
        mutation_history = []
        
        generation = 0
        best_overall = float('-inf')
        
        # Clear log files
        open(self.log_file, 'w').close()
        open(self.constraint_log, 'w').close()
        open(self.mutation_log, 'w').close()
        
        # Write headers
        with open(self.mutation_log, 'w') as f:
            f.write("Generation,Mutation_Rate\n")
        
        while True:
            generation += 1
            
            # Evaluate fitness
            ga._evaluate_population()

            # Get metrics
            prev_avg = fitness_history[-1]['average'] if fitness_history else None
            gen_metrics = ga._get_generation_metrics(prev_avg)
            fitness_history.append(gen_metrics)
            
            # Get best schedule for constraint analysis
            best_idx = ga.fitness_scores.index(max(ga.fitness_scores))
            best_schedule = ga.population[best_idx]
            
            # Track constraints
            constraints = self._get_constraint_violations(best_schedule)
            constraint_history.append(constraints)
            
            # Update best overall
            if gen_metrics['best'] > best_overall:
                best_overall = gen_metrics['best']
                self._log_best_fitness(generation, gen_metrics['best'])
            
            # Print progress
            if generation % 10 == 0 or generation < 5:
                self._print_generation(generation, gen_metrics, constraints)
                self._log_constraints(generation, constraints)
            
            # Log mutation rate
            with open(self.mutation_log, 'a') as f:
                f.write(f"{generation},{ga.mutation_rate:.8f}\n")
            
            # Check termination
            if generation >= self.config.MIN_GENERATIONS:
                if gen_metrics['improvement'] < self.config.IMPROVEMENT_THRESHOLD * 100:
                    print(f"\nConverged after {generation} generations")
                    print(f"Improvement rate: {gen_metrics['improvement']:.2f}% "
                          f"(< {self.config.IMPROVEMENT_THRESHOLD*100}%)\n")
                    break
                elif generation % 50 == 0 and generation < 300:
                    ga._adjust_mutation_rate()
            
            # Selection and reproduction
            new_population = ga._selection_and_reproduction()
            ga._mutate_population(new_population)
            
            # Elitism
            best_idx = ga.fitness_scores.index(max(ga.fitness_scores))
            ga.population = [ga.population[best_idx]] + new_population[:-1]
        # Generate required fitness chart
        try:
            import plotext as plt
            generations = list(range(len(fitness_history)))
            plt.clear_figure()
            plt.plot(generations, [m['best'] for m in fitness_history], label="Best")
            plt.plot(generations, [m['average'] for m in fitness_history], label="Average")
            plt.plot(generations, [m['worst'] for m in fitness_history], label="Worst")
            plt.title("Fitness Over Generations")
            plt.xlabel("Generation")
            plt.ylabel("Fitness")
            plt.show()
        except ImportError:
            print("Install plotext for CLI charts: pip install plotext")    
        
        # Also save matplotlib version to file
        from chart_generator import ChartGenerator
        ChartGenerator(self.config).plot_fitness_evolution(fitness_history, "fitness_evolution.png")
        print("Saved fitness_evolution.png")

        
        # Final results
        self._print_final_results(ga, fitness_history, constraint_history)
        
        return ga.population[best_idx], fitness_history
    
    def _get_constraint_violations(self, schedule):
        """Calculate all constraint violations"""
        violations = {}
        
        # Room conflicts
        violations['room_conflicts'] = len(self.validator.get_room_conflicts(schedule))
        
        # Room size violations
        room_violations = self.validator.get_room_violations(schedule)
        violations['room_too_small'] = sum(1 for v in room_violations if v['type'] == 'too_small')
        violations['room_too_large'] = sum(1 for v in room_violations if v['type'] in ['too_large_1.5x', 'too_large_3x'])
        violations['total_room_violations'] = len(room_violations)
        
        # Facilitator violations
        loads, time_loads = self.validator.get_facilitator_loads(schedule)
        violations['facilitator_overload'] = sum(
            1 for f, load in loads.items() 
            if (load > 4 and f != "Tyler") or (f == "Tyler" and load > 5)
        )
        
        violations['facilitator_underload'] = sum(
            1 for f, load in loads.items() 
            if load < 3 and f != "Tyler"
        )
        
        # SLA special rules
        sla101_status = self.validator.get_sla_101_status(schedule)
        sla191_status = self.validator.get_sla_191_status(schedule)
        
        violations['sla101_same_time'] = 1 if sla101_status and sla101_status['same_time'] else 0
        violations['sla191_same_time'] = 1 if sla191_status and sla191_status['same_time'] else 0
        violations['sla101_separation'] = 0 if sla101_status and sla101_status['time_diff'] > 4 else 1
        violations['sla191_separation'] = 0 if sla191_status and sla191_status['time_diff'] > 4 else 1
        
        violations['total_violations'] = (
            violations['room_conflicts'] + 
            violations['total_room_violations'] + 
            violations['facilitator_overload']
        )
        
        return violations
    
    def _print_generation(self, generation, metrics, constraints):
        """Print generation statistics"""
        print(f"Generation {generation:<5} | Best={metrics['best']:>7.4f} | "
              f"Avg={metrics['average']:>7.4f} | Worst={metrics['worst']:>7.4f} | "
              f"Improve={metrics['improvement']:>6.2f}%")
        print(f"  Violations: Room={constraints['room_conflicts']} | "
              f"RoomSize={constraints['total_room_violations']} | "
              f"FacLoad={constraints['facilitator_overload']}")
    
    def _log_best_fitness(self, generation, fitness):
        """Log best fitness found"""
        with open(self.log_file, 'a') as f:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            f.write(f"[{timestamp}] Generation {generation}: Best Fitness = {fitness:.4f}\n")
    
    def _log_constraints(self, generation, constraints):
        """Log constraint violations"""
        with open(self.constraint_log, 'a') as f:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            f.write(f"\n[{timestamp}] Generation {generation}\n")
            f.write("-" * 60 + "\n")
            f.write(f"Room Conflicts: {constraints['room_conflicts']}\n")
            f.write(f"Room Size Violations: {constraints['total_room_violations']}\n")
            f.write(f"  - Too Small: {constraints['room_too_small']}\n")
            f.write(f"  - Too Large: {constraints['room_too_large']}\n")
            f.write(f"Facilitator Violations:\n")
            f.write(f"  - Overload: {constraints['facilitator_overload']}\n")
            f.write(f"  - Underload: {constraints['facilitator_underload']}\n")
            f.write(f"SLA 101 Same Time: {constraints['sla101_same_time']}\n")
            f.write(f"SLA 191 Same Time: {constraints['sla191_same_time']}\n")
            f.write(f"Total Violations: {constraints['total_violations']}\n")
    
    def _print_final_results(self, ga, fitness_history, constraint_history):
        """Print final results"""
        print("\n" + "="*80)
        print("FINAL RESULTS")
        print("="*80)
        
        final_metrics = fitness_history[-1]
        final_constraints = constraint_history[-1]
        
        print(f"\nFitness Summary:")
        print(f"  Best:    {final_metrics['best']:.4f}")
        print(f"  Average: {final_metrics['average']:.4f}")
        print(f"  Worst:   {final_metrics['worst']:.4f}")
        print(f"  Generations: {len(fitness_history)}")
        
        print(f"\nConstraint Violations (Final Generation):")
        print(f"  Room Conflicts: {final_constraints['room_conflicts']}")
        print(f"  Room Size Issues: {final_constraints['total_room_violations']}")
        print(f"  Facilitator Overload: {final_constraints['facilitator_overload']}")
        print(f"  SLA 101 Issues: {final_constraints['sla101_same_time'] + final_constraints['sla101_separation']}")
        print(f"  SLA 191 Issues: {final_constraints['sla191_same_time'] + final_constraints['sla191_separation']}")
        print(f"  Total Violations: {final_constraints['total_violations']}")
        
        print(f"\nFiles Generated:")
        print(f"  - schedule_log.txt (Timestamped best fitness)")
        print(f"  - constraint_violations_log.txt (Detailed violations)")
        print(f"  - mutation_rate_log.txt (Mutation rate tracking)")
        print(f"  - fitness_history_*.csv (Fitness data export)")
        
        print("\n" + "="*80)


def main():
    """Main entry point"""
    config = Config()
    cli = EnhancedCLI(config)
    
    best_schedule, fitness_history = cli.run()
    
    # Print final schedule
    output_manager = OutputManager()
    output_manager.print_schedule(best_schedule)
    output_manager.export_fitness_to_csv(fitness_history)


if __name__ == "__main__":
    main()
