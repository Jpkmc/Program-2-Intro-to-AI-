"""
CS 461 AI - Program 2: Genetic Algorithm for Activity Scheduling
Main entry point for the SLA scheduling system
Supports both CLI and GUI modes
"""

import sys
import argparse
from genetic_algorithm import GeneticAlgorithm
from config import Config
from output_manager import OutputManager
from cli_enhanced import EnhancedCLI


def main_cli():
    """Main entry point for CLI mode"""
    config = Config()
    cli = EnhancedCLI(config)
    best_schedule, fitness_history = cli.run()
    
    # Print schedule
    output_manager = OutputManager()
    output_manager.print_schedule(best_schedule)
    output_manager.export_fitness_to_csv(fitness_history)
    
    print("\n✓ Scheduling complete! Check output files for results.")


def main_gui():
    """Main entry point for GUI mode"""
    from gui import main as gui_main
    gui_main()


def main():
    """Main entry point - supports both CLI and GUI modes"""
    parser = argparse.ArgumentParser(description='SLA Scheduling Genetic Algorithm')
    parser.add_argument('--gui', action='store_true', help='Launch GUI interface')
    parser.add_argument('--cli', action='store_true', help='Use enhanced CLI (default)')
    
    args = parser.parse_args()
    
    # Default to CLI if no option specified
    if args.gui:
        print("Launching GUI Interface...")
        main_gui()
    else:
        main_cli()


if __name__ == "__main__":
    main()
