"""
Output management module for displaying and exporting results
"""

import csv
from datetime import datetime
from config import Config


class OutputManager:
    """Manages all output operations (console, files, charts)"""
    
    def __init__(self):
        self.config = Config()
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    def print_fitness_metrics(self, fitness_history):
        """Print fitness metrics for all generations"""
        print("\n" + "="*80)
        print("FINAL FITNESS METRICS")
        print("="*80)
        
        print(f"\n{'Gen':<5} {'Best':<12} {'Average':<12} {'Worst':<12} {'Improvement':<12}")
        print("-" * 53)
        
        for i, metrics in enumerate(fitness_history):
            print(f"{i:<5} {metrics['best']:<12.4f} {metrics['average']:<12.4f} "
                  f"{metrics['worst']:<12.4f} {metrics['improvement']:<12.2f}%")
        
        # Print final summary
        final = fitness_history[-1]
        print("\n" + "="*80)
        print(f"Final Best Fitness: {final['best']:.4f}")
        print(f"Final Average Fitness: {final['average']:.4f}")
        print(f"Final Worst Fitness: {final['worst']:.4f}")
        print(f"Total Generations: {len(fitness_history)}")
        print("="*80)
    
    def print_schedule(self, schedule, num_activities=None):
        """
        Print schedule in organized format
        
        Args:
            schedule: The schedule to print
            num_activities: Number of activities to print (None for all)
        """
        print("\n" + "="*100)
        print("SCHEDULE OUTPUT")
        print("="*100)
        
        # Organize by time slot
        schedule_by_time = self._organize_by_time(schedule)
        
        # Print by time
        print("\nSchedule by Time Slot:")
        print("-" * 100)
        print(f"{'Time':<10} {'Activity':<12} {'Room':<15} {'Capacity':<10} {'Enrollment':<12} {'Facilitator':<12}")
        print("-" * 100)
        
        activity_count = 0
        for time in self.config.TIMES:
            if time in schedule_by_time:
                for activity_name, assignment in schedule_by_time[time]:
                    room = assignment['room']
                    capacity = self.config.ROOMS[room]
                    enrollment = self.config.ACTIVITIES[activity_name]['enrollment']
                    facilitator = assignment['facilitator']
                    
                    print(f"{time:<10} {activity_name:<12} {room:<15} {capacity:<10} "
                          f"{enrollment:<12} {facilitator:<12}")
                    
                    activity_count += 1
                    if num_activities and activity_count >= num_activities:
                        break
            
            if num_activities and activity_count >= num_activities:
                break
        
        print("-" * 100)
        
        # Print by activity
        print("\nSchedule by Activity:")
        print("-" * 100)
        print(f"{'Activity':<12} {'Time':<10} {'Room':<15} {'Facilitator':<12}")
        print("-" * 100)
        
        activity_count = 0
        for activity_name in sorted(schedule.keys()):
            assignment = schedule[activity_name]
            print(f"{activity_name:<12} {assignment['time']:<10} "
                  f"{assignment['room']:<15} {assignment['facilitator']:<12}")
            
            activity_count += 1
            if num_activities and activity_count >= num_activities:
                break
        
        print("-" * 100)
        
        # Print constraint violations
        print("\nConstraint Analysis:")
        print("-" * 100)
        self._print_constraint_violations(schedule)
    
    def _organize_by_time(self, schedule):
        """Organize schedule by time slots"""
        schedule_by_time = {}
        
        for activity_name, assignment in schedule.items():
            time = assignment['time']
            if time not in schedule_by_time:
                schedule_by_time[time] = []
            schedule_by_time[time].append((activity_name, assignment))
        
        return schedule_by_time
    
    def _print_constraint_violations(self, schedule):
        """Print analysis of constraint violations"""
        violations = {
            'room_conflicts': 0,
            'room_size_violations': 0,
            'facilitator_overload': 0,
        }
        
        # Check room conflicts
        for activity1, assignment1 in schedule.items():
            for activity2, assignment2 in schedule.items():
                if activity1 < activity2:  # Avoid duplicates
                    if (assignment1['time'] == assignment2['time'] and 
                        assignment1['room'] == assignment2['room']):
                        violations['room_conflicts'] += 1
        
        # Check room size violations
        for activity_name, assignment in schedule.items():
            enrollment = self.config.ACTIVITIES[activity_name]['enrollment']
            room_capacity = self.config.ROOMS[assignment['room']]
            if room_capacity < enrollment:
                violations['room_size_violations'] += 1
        
        # Check facilitator load
        facilitator_loads = {}
        for activity_name, assignment in schedule.items():
            facilitator = assignment['facilitator']
            facilitator_loads[facilitator] = facilitator_loads.get(facilitator, 0) + 1
        
        for facilitator, load in facilitator_loads.items():
            if load > 4 and facilitator != "Tyler":
                violations['facilitator_overload'] += 1
            elif facilitator == "Tyler" and load > 5:
                violations['facilitator_overload'] += 1
        
        print(f"Room Conflicts: {violations['room_conflicts']}")
        print(f"Room Size Violations: {violations['room_size_violations']}")
        print(f"Facilitator Overload Instances: {violations['facilitator_overload']}")
    
    def export_fitness_to_csv(self, fitness_history):
        """Export fitness history to CSV file"""
        filename = f"fitness_history_{self.timestamp}.csv"
        
        with open(filename, 'w', newline='') as csvfile:
            fieldnames = ['generation', 'best', 'average', 'worst', 'improvement']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            
            writer.writeheader()
            for i, metrics in enumerate(fitness_history):
                writer.writerow({
                    'generation': i,
                    'best': f"{metrics['best']:.6f}",
                    'average': f"{metrics['average']:.6f}",
                    'worst': f"{metrics['worst']:.6f}",
                    'improvement': f"{metrics['improvement']:.2f}"
                })
        
        print(f"\nFitness history exported to: {filename}")
    
    def create_fitness_chart(self, fitness_history):
        """Create and display fitness chart using plotext"""
        try:
            import plotext as plt
            
            generations = list(range(len(fitness_history)))
            best_fitness = [m['best'] for m in fitness_history]
            avg_fitness = [m['average'] for m in fitness_history]
            worst_fitness = [m['worst'] for m in fitness_history]
            
            # Create plot
            plt.simple_bar(generations, best_fitness, title="Fitness Over Generations")
            plt.show()
            
        except ImportError:
            print("\nNote: Install 'plotext' for visualization: pip install plotext")
    
    def save_log_file(self, best_fitness, generation):
        """Save timestamped log entry for best fitness"""
        log_file = "schedule_log.txt"
        
        with open(log_file, 'a') as f:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            f.write(f"[{timestamp}] Generation {generation}: Best Fitness = {best_fitness:.4f}\n")
    
    def get_constraint_summary(self, schedule):
        """Get a summary of all constraint violations"""
        from utils import ConstraintValidator
        validator = ConstraintValidator(self.config)
        
        summary = {
            'room_conflicts': len(validator.get_room_conflicts(schedule)),
            'room_violations': len(validator.get_room_violations(schedule)),
        }
        
        loads, time_loads = validator.get_facilitator_loads(schedule)
        summary['facilitator_overload'] = sum(
            1 for f, load in loads.items() 
            if (load > 4 and f != "Tyler") or (f == "Tyler" and load > 5)
        )
        
        # Check SLA special rules
        sla101_status = validator.get_sla_101_status(schedule)
        sla191_status = validator.get_sla_191_status(schedule)
        
        sla_violations = 0
        if sla101_status and sla101_status['same_time']:
            sla_violations += 1
        if sla191_status and sla191_status['same_time']:
            sla_violations += 1
        
        summary['sla_special_violations'] = sla_violations
        summary['total_violations'] = sum(summary.values())
        
        return summary
