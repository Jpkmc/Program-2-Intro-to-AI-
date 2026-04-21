# SLA Scheduling System - Genetic Algorithm

A comprehensive genetic algorithm implementation for optimizing activity scheduling for the Seminar Learning Association (SLA).

## Overview

This program uses a genetic algorithm to create optimal schedules for 11 activities across 7 rooms and 6 time slots with 10 available facilitators. It considers multiple constraints including room capacity, facilitator preferences, and activity-specific requirements.

## Project Structure

### Core Modules

- **main.py** - Entry point for the scheduling system
- **config.py** - Configuration, constants, and all activities/rooms/facilitators data
- **genetic_algorithm.py** - Main GA implementation (population, selection, crossover, mutation)
- **fitness_evaluator.py** - Comprehensive fitness function implementation
- **output_manager.py** - Output formatting, CSV export, and visualization
- **utils.py** - Constraint validation and schedule analysis utilities

## Features

### Genetic Algorithm Features
- Population size ≥ 250
- Minimum 100 generations with adaptive termination
- Softmax normalization for selection probabilities
- Uniform crossover for offspring generation
- Mutation rate: 0.01 (adjustable and reduces over time)
- Elitism: best solution preserved each generation

### Fitness Function
Comprehensive scoring based on:
- Room conflicts and capacity constraints
- Facilitator preferences (preferred/other/unknown)
- Facilitator workload management
- Special constraints for SLA101, SLA191, and their interactions
- Building proximity rules

### Output & Reporting
- Real-time generation statistics (best, average, worst fitness)
- Schedule display organized by time and activity
- Constraint violation analysis
- CSV export of fitness history
- CLI charts using plotext
- Timestamped log file of best fitness values

## Installation

```bash
pip install -r requirements.txt
```

## Running the Program

```bash
python main.py
```

The program will:
1. Initialize a random population of 250 schedules
2. Run the genetic algorithm for at least 100 generations
3. Output fitness metrics each generation
4. Save results to CSV and display schedule
5. Continue until improvement rate drops below 1%

## Configuration

Edit `config.py` to adjust:
- `POPULATION_SIZE` - Number of schedules per generation
- `INITIAL_MUTATION_RATE` - Starting mutation probability (0.01)
- `MIN_GENERATIONS` - Minimum generations to run (100)
- `IMPROVEMENT_THRESHOLD` - Termination threshold (0.01 = 1%)

## Mutation Rate Adjustment

The program automatically reduces the mutation rate by half every 50 generations after generation 100 if improvement continues. This helps fine-tune solutions in later generations.

## Output Files

- `fitness_history_*.csv` - Detailed fitness metrics for each generation
- `schedule_log.txt` - Timestamped best fitness log
- Console output - Real-time progress and final schedule

## Architecture Notes

The code is fully modular:
- **Separation of Concerns**: Each module handles one responsibility
- **Parallelizable**: Fitness evaluation and mutation can easily be parallelized
- **Extensible**: Easy to add new constraints or modify fitness function
- **Testable**: Each component can be tested independently

## Algorithm Overview

1. **Initialization** - Create 250 random valid schedules
2. **Evaluation** - Score each schedule using fitness function
3. **Selection** - Use softmax normalization to select parents proportional to fitness
4. **Crossover** - Create offspring by uniform crossover of parent genes
5. **Mutation** - Randomly modify genes at mutation rate 0.01
6. **Elitism** - Preserve best solution for next generation
7. **Repeat** - Until convergence (< 1% improvement) or 100+ generations

## Fitness Metrics Tracked

- **Best Fitness** - Highest fitness in current generation
- **Average Fitness** - Mean fitness of population
- **Worst Fitness** - Lowest fitness in current generation
- **Improvement %** - Generation-to-generation improvement rate

## Constraints Implemented

✓ Room conflicts (same time, same room)
✓ Room capacity violations
✓ Facilitator preferences (preferred/other/unknown)
✓ Facilitator workload (per time slot and total)
✓ SLA101 section separation
✓ SLA191 section separation
✓ SLA101/191 interaction penalties and bonuses
✓ Building proximity rules
✓ Facilitator consecutive time slot handling

## Future Enhancements

- GUI implementation with real-time plots
- Automatic mutation rate adjustment
- Parallel fitness evaluation
- Advanced visualization (heatmaps, conflict graphs)
- Export to ICS calendar format
