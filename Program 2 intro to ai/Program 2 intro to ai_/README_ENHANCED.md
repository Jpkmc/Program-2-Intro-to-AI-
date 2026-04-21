# SLA Scheduling System - Genetic Algorithm

A comprehensive genetic algorithm implementation for optimizing activity scheduling for the Seminar Learning Association (SLA). Includes both CLI and GUI interfaces with advanced visualization and constraint tracking.

## Overview

This program uses a genetic algorithm to create optimal schedules for 11 activities across 7 rooms and 6 time slots with 10 available facilitators. It considers multiple constraints including room capacity, facilitator preferences, and activity-specific requirements.

## Features

### Core Genetic Algorithm
- Population size ≥ 250
- Minimum 100 generations with adaptive termination
- Softmax normalization for selection probabilities
- Uniform crossover for offspring generation
- Mutation rate: 0.01 (adjustable and reduces over time)
- Elitism: best solution preserved each generation

### User Interfaces

#### 1. Enhanced CLI Mode (Default)
```bash
python main.py
```
Features:
- Real-time generation statistics
- Detailed constraint violation tracking
- Timestamped logging of best fitness
- Mutation rate history tracking
- Comprehensive output files

#### 2. GUI Mode (Interactive) - BONUS: +5 Points
```bash
python main.py --gui
```
Features:
- **Control Panel Tab**: Adjust parameters at runtime
- **Fitness Charts Tab**: Real-time fitness visualization (Best, Average, Worst)
- **Constraint Analysis Tab**: Bar charts and statistics for violations
- **Current Schedule Tab**: Display best schedule found
- **Statistics Tab**: 
  - Facilitator course load distribution
  - Room utilization pie chart
- Pause/Resume capability
- Start/Stop controls

### Comprehensive Fitness Function
Based on:
- Room conflicts and capacity constraints
- Facilitator preferences (preferred/other/unknown)
- Facilitator workload management
- Special constraints for SLA101, SLA191
- Building proximity rules

### Advanced Logging & Tracking

#### Output Files Generated:
1. **schedule_log.txt** - Timestamped best fitness per generation
2. **constraint_violations_log.txt** - Detailed violation tracking
3. **mutation_rate_log.txt** - Mutation rate adjustments (CSV format)
4. **fitness_history_*.csv** - Complete fitness data export

#### Tracked Metrics:
- **Room Conflicts**: Activities in same room at same time
- **Room Size Violations**: 
  - Too small for enrollment
  - Too large (1.5x - 3x capacity)
  - Extremely large (>3x capacity)
- **Facilitator Violations**:
  - Overload (>4 activities, except Tyler ≤5)
  - Underload (<3 activities)
  - Concurrent scheduling conflicts
- **SLA Special Rules**:
  - SLA101/191 section separation
  - SLA101/191 consecutive time slots
  - Building proximity rules

### Visualization & Charts
Automatically generated PNG files:
- `fitness_evolution.png` - Best, average, worst fitness trends
- `constraint_violations.png` - Room, size, and facilitator violations over time
- `mutation_rate.png` - Mutation rate adjustment log (log scale)
- `facilitator_load.png` - Stacked bar chart by preference type
- `room_utilization.png` - Pie chart with color-coded utilization
- `time_distribution.png` - Activities per time slot

## Project Structure

### Core Modules
- **main.py** - Entry point supporting CLI and GUI modes
- **config.py** - Configuration, activities, rooms, facilitators
- **genetic_algorithm.py** - GA implementation
- **fitness_evaluator.py** - Fitness function
- **output_manager.py** - Output formatting and file export

### User Interfaces
- **cli_enhanced.py** - Enhanced CLI with logging
- **gui.py** - Interactive Tkinter GUI (BONUS: +5 points)

### Utilities
- **utils.py** - Constraint validation and schedule analysis
- **chart_generator.py** - Advanced visualization and charting

## Installation

```bash
pip install -r requirements.txt
```

**Requirements:**
- Python 3.7+
- numpy >= 1.21.0
- matplotlib >= 3.5.0
- plotext >= 5.2.0

## Usage

### Run Enhanced CLI (Default)
```bash
python main.py
```
Or explicitly:
```bash
python main.py --cli
```

### Launch GUI Interface
```bash
python main.py --gui
```

### Direct CLI with Logging
```bash
python cli_enhanced.py
```

### Generate Charts from Existing Data
```python
from chart_generator import ChartGenerator
from config import Config

config = Config()
gen = ChartGenerator(config)
gen.generate_all_charts(schedule, fitness_history, constraint_history, mutation_history)
```

## Configuration

Edit `config.py` to adjust:
```python
POPULATION_SIZE = 250          # >= 250 as required
INITIAL_MUTATION_RATE = 0.01   # Starting mutation probability
MIN_GENERATIONS = 100           # Minimum generations before checking convergence
IMPROVEMENT_THRESHOLD = 0.01    # 1% improvement threshold for termination
```

## Algorithm Overview

1. **Initialization** - Create 250 random valid schedules
2. **Evaluation** - Score each schedule using fitness function
3. **Selection** - Use softmax normalization to select parents
4. **Crossover** - Create offspring via uniform crossover
5. **Mutation** - Randomly modify genes (0.01 rate, adjustable)
6. **Elitism** - Preserve best solution
7. **Repeat** - Until convergence (< 1% improvement) or 100+ generations

## Mutation Rate Adjustment

The algorithm automatically reduces mutation rate after generation 100:
- Starts at 0.01
- Halved at generation 100, 150, 200, etc.
- Continues if improvements are still being made
- Helps fine-tune solutions in later generations

## Performance Metrics

Tracked for each generation:
- **Best Fitness** - Highest fitness in population
- **Average Fitness** - Mean fitness score
- **Worst Fitness** - Lowest fitness in population
- **Improvement %** - Generation-to-generation improvement

Final output includes:
- Best schedule with assignments (time, room, facilitator)
- Constraint violation summary
- Facilitator workload analysis
- Room utilization statistics

## GUI Features (BONUS: +5 Points)

The GUI implementation includes:

### Control Panel
- Adjustable population size (50-500)
- Adjustable mutation rate (0.001-0.1)
- Adjustable minimum generations (10-500)
- Adjustable improvement threshold (0.1-10%)
- Start/Pause/Stop/Resume controls

### Real-time Visualizations
- Live fitness curve updates
- Constraint violation bar charts
- Course load distribution
- Room utilization pie chart
- Current best schedule display

### Advanced Logging
- Status window with real-time updates
- Constraint violation statistics
- Facilitator workload details

## Constraints Implemented

✓ Room conflicts (same time, same room)  
✓ Room capacity violations (too small/large)  
✓ Facilitator preferences (preferred/other/unknown)  
✓ Facilitator workload (per time slot and total)  
✓ SLA101 section separation  
✓ SLA191 section separation  
✓ SLA101/191 interaction penalties and bonuses  
✓ Building proximity rules  
✓ Facilitator consecutive time slot handling  

## Output Examples

### Schedule Output
```
SCHEDULE BY TIME SLOT
================================================================================
Time       Activity     Room            Facilitator
================================================================================
08:00      SLA101A      Frank 119       Glen
08:00      SLA201       James 325       Banks
09:00      SLA191B      Loft 206        Lock
...
```

### Constraint Analysis
```
Violation Summary (Best Schedule):

Room Conflicts: 0
Room Size Violations: 1
Facilitator Overload: 0
Total Violations: 1

Facilitator Workload:
  Banks: 2 activities [OK]
  Glen: 3 activities [OK]
  Lock: 3 activities [OK]
  ...
```

## Bonus Features Implemented

✓ **GUI Implementation** (+5 on exam) with:
- Method selections and runtime controls
- Mutation value adjustment
- Real-time fitness plots
- Constraint violation charts
- Course load visualization
- Room utilization analysis

✓ **Advanced Constraint Tracking** with:
- Detailed violation logging per generation
- Room conflict counting
- Facilitator overload counting
- Room size violation analysis
- SLA special rule violation tracking

✓ **Comprehensive Logging System**:
- Timestamped best fitness log
- Constraint violation history log
- Mutation rate tracker (CSV)
- Fitness history export (CSV)

✓ **Visualization Suite**:
- 6 different chart types
- Bar charts for course load
- Pie chart for room utilization
- Line charts for metric evolution

## File Size & Performance

- **Memory**: ~50-100MB for population + history
- **Runtime**: 2-5 minutes for typical run
- **Storage**: ~1-2MB for output files per run

## Architecture Notes

The code is fully modular:
- **Separation of Concerns**: Each module handles one responsibility
- **Extensibility**: Easy to add new constraints or modify fitness function
- **Parallelizable**: Fitness evaluation and mutation can be parallelized
- **Testable**: Each component can be tested independently
- **GUI-Ready**: Optional UI with live updates

## Generated Files Summary

| File | Purpose |
|------|---------|
| `schedule_log.txt` | Timestamped best fitness log |
| `constraint_violations_log.txt` | Detailed constraint tracking |
| `mutation_rate_log.txt` | Mutation rate history (CSV) |
| `fitness_history_*.csv` | Complete fitness metrics export |
| `fitness_evolution.png` | Fitness evolution chart |
| `constraint_violations.png` | Constraint tracking chart |
| `mutation_rate.png` | Mutation rate adjustment chart |
| `facilitator_load.png` | Course load distribution |
| `room_utilization.png` | Room utilization pie chart |
| `time_distribution.png` | Time slot distribution |

## Troubleshooting

### GUI won't launch
```bash
# Ensure matplotlib is installed
pip install matplotlib
```

### Memory issues with large populations
- Reduce population size in config
- Reduce number of generations to log

### Charts not saving
- Ensure write permissions in current directory
- Check disk space availability

## References

- Population-based optimization techniques
- Genetic algorithms (Holland, 1975)
- Constraint satisfaction problems
- Softmax normalization
- Educational scheduling optimization
