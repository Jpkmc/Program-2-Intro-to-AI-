"""
Advanced visualization and charting utilities
"""

import matplotlib.pyplot as plt
import csv
from config import Config
from utils import ConstraintValidator, ScheduleAnalyzer


class ChartGenerator:
    """Generate various charts and visualizations"""
    
    def __init__(self, config):
        self.config = config
        self.validator = ConstraintValidator(config)
        self.analyzer = ScheduleAnalyzer(config)
    
    def plot_fitness_evolution(self, fitness_history, filename=None):
        """Plot fitness evolution over generations"""
        fig, ax = plt.subplots(figsize=(12, 6))
        
        generations = list(range(len(fitness_history)))
        best = [m['best'] for m in fitness_history]
        avg = [m['average'] for m in fitness_history]
        worst = [m['worst'] for m in fitness_history]
        
        ax.plot(generations, best, label='Best', linewidth=2, color='green')
        ax.plot(generations, avg, label='Average', linewidth=2, color='blue')
        ax.plot(generations, worst, label='Worst', linewidth=2, color='red')
        
        ax.fill_between(generations, best, avg, alpha=0.2, color='green')
        ax.fill_between(generations, avg, worst, alpha=0.2, color='red')
        
        ax.set_xlabel('Generation')
        ax.set_ylabel('Fitness Score')
        ax.set_title('Fitness Evolution Over Generations')
        ax.legend(loc='best')
        ax.grid(True, alpha=0.3)
        
        if filename:
            plt.savefig(filename, dpi=300, bbox_inches='tight')
        else:
            plt.show()
        plt.close()
    
    def plot_constraint_violations(self, constraint_history, filename=None):
        """Plot constraint violations over generations"""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
        
        generations = list(range(len(constraint_history)))
        
        # Left plot: All violations
        room_conflicts = [c['room_conflicts'] for c in constraint_history]
        room_violations = [c['total_room_violations'] for c in constraint_history]
        fac_overload = [c['facilitator_overload'] for c in constraint_history]
        
        ax1.plot(generations, room_conflicts, label='Room Conflicts', marker='o')
        ax1.plot(generations, room_violations, label='Room Size Issues', marker='s')
        ax1.plot(generations, fac_overload, label='Facilitator Overload', marker='^')
        
        ax1.set_xlabel('Generation')
        ax1.set_ylabel('Violation Count')
        ax1.set_title('Constraint Violations Over Time')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # Right plot: SLA violations
        sla101_issues = [c.get('sla101_same_time', 0) + c.get('sla101_separation', 0) 
                        for c in constraint_history]
        sla191_issues = [c.get('sla191_same_time', 0) + c.get('sla191_separation', 0) 
                        for c in constraint_history]
        
        ax2.plot(generations, sla101_issues, label='SLA 101 Issues', marker='o')
        ax2.plot(generations, sla191_issues, label='SLA 191 Issues', marker='s')
        
        ax2.set_xlabel('Generation')
        ax2.set_ylabel('Issue Count')
        ax2.set_title('SLA Special Rule Violations')
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        
        fig.tight_layout()
        
        if filename:
            plt.savefig(filename, dpi=300, bbox_inches='tight')
        else:
            plt.show()
        plt.close()
    
    def plot_mutation_rate(self, mutation_history, filename=None):
        """Plot mutation rate over generations"""
        fig, ax = plt.subplots(figsize=(10, 5))
        
        generations = list(range(len(mutation_history)))
        
        ax.plot(generations, mutation_history, linewidth=2, color='purple', marker='o', markersize=3)
        ax.set_xlabel('Generation')
        ax.set_ylabel('Mutation Rate')
        ax.set_title('Mutation Rate Adjustment Over Generations')
        ax.grid(True, alpha=0.3)
        ax.set_yscale('log')
        
        if filename:
            plt.savefig(filename, dpi=300, bbox_inches='tight')
        else:
            plt.show()
        plt.close()
    
    def plot_facilitator_load(self, schedule, filename=None):
        """Plot facilitator workload distribution"""
        facilitator_stats = self.analyzer.get_facilitator_stats(schedule)
        
        facilitators = list(facilitator_stats.keys())
        loads = [facilitator_stats[f]['total_activities'] for f in facilitators]
        preferred = [facilitator_stats[f]['preferred_count'] for f in facilitators]
        other = [facilitator_stats[f]['other_count'] for f in facilitators]
        unknown = [facilitator_stats[f]['unknown_count'] for f in facilitators]
        
        fig, ax = plt.subplots(figsize=(12, 6))
        
        x = range(len(facilitators))
        width = 0.6
        
        p1 = ax.bar(x, preferred, width, label='Preferred', color='green', alpha=0.8)
        p2 = ax.bar(x, other, width, bottom=preferred, label='Other', color='orange', alpha=0.8)
        p3 = ax.bar(x, unknown, width, bottom=[p+o for p, o in zip(preferred, other)], 
                    label='Unknown', color='red', alpha=0.8)
        
        ax.set_ylabel('Number of Activities')
        ax.set_title('Facilitator Course Load by Preference Type')
        ax.set_xticks(x)
        ax.set_xticklabels(facilitators, rotation=45, ha='right')
        ax.legend()
        ax.grid(True, alpha=0.3, axis='y')
        
        # Add total labels
        for i, total in enumerate(loads):
            ax.text(i, total + 0.5, str(total), ha='center', va='bottom', fontweight='bold')
        
        fig.tight_layout()
        
        if filename:
            plt.savefig(filename, dpi=300, bbox_inches='tight')
        else:
            plt.show()
        plt.close()
    
    def plot_room_utilization(self, schedule, filename=None):
        """Plot room utilization as pie chart"""
        utilization = self.analyzer.get_utilization_stats(schedule)
        
        rooms = list(utilization.keys())
        percentages = []
        labels = []
        
        for room in rooms:
            capacity = utilization[room]['capacity']
            enrollment = utilization[room]['total_enrollment']
            pct = (enrollment / capacity * 100) if capacity > 0 else 0
            percentages.append(pct)
            labels.append(f"{room}\n({enrollment}/{capacity})")
        
        # Define colors based on utilization
        colors = ['green' if 75 <= p <= 100 else 'orange' if 50 <= p < 75 else 'red' 
                  for p in percentages]
        
        fig, ax = plt.subplots(figsize=(12, 8))
        
        wedges, texts, autotexts = ax.pie(percentages, labels=labels, autopct='%1.1f%%',
                                           colors=colors, startangle=90)
        
        # Enhance text
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontweight('bold')
        
        ax.set_title('Room Utilization by Enrollment Capacity')
        
        # Add legend
        from matplotlib.patches import Patch
        legend_elements = [
            Patch(facecolor='green', label='Optimal (75-100%)'),
            Patch(facecolor='orange', label='Acceptable (50-75%)'),
            Patch(facecolor='red', label='Poor (<50% or >100%)')
        ]
        ax.legend(handles=legend_elements, loc='upper left', bbox_to_anchor=(1, 1))
        
        fig.tight_layout()
        
        if filename:
            plt.savefig(filename, dpi=300, bbox_inches='tight')
        else:
            plt.show()
        plt.close()
    
    def plot_time_distribution(self, schedule, filename=None):
        """Plot activity distribution across time slots"""
        time_dist = self.analyzer.get_time_distribution(schedule)
        
        times = list(time_dist.keys())
        activities = [time_dist[t] for t in times]
        
        fig, ax = plt.subplots(figsize=(10, 5))
        
        bars = ax.bar(times, activities, color='steelblue', alpha=0.8, edgecolor='black')
        
        ax.set_ylabel('Number of Activities')
        ax.set_xlabel('Time Slot')
        ax.set_title('Activity Distribution by Time Slot')
        ax.grid(True, alpha=0.3, axis='y')
        
        # Add value labels on bars
        for bar, count in zip(bars, activities):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{int(count)}', ha='center', va='bottom', fontweight='bold')
        
        fig.tight_layout()
        
        if filename:
            plt.savefig(filename, dpi=300, bbox_inches='tight')
        else:
            plt.show()
        plt.close()
    
    def generate_all_charts(self, schedule, fitness_history, constraint_history, 
                          mutation_history, output_dir="."):
        """Generate all visualization charts"""
        print("Generating visualization charts...")
        
        charts = [
            ("fitness_evolution.png", 
             lambda: self.plot_fitness_evolution(fitness_history, f"{output_dir}/fitness_evolution.png")),
            ("constraint_violations.png",
             lambda: self.plot_constraint_violations(constraint_history, f"{output_dir}/constraint_violations.png")),
            ("mutation_rate.png",
             lambda: self.plot_mutation_rate(mutation_history, f"{output_dir}/mutation_rate.png")),
            ("facilitator_load.png",
             lambda: self.plot_facilitator_load(schedule, f"{output_dir}/facilitator_load.png")),
            ("room_utilization.png",
             lambda: self.plot_room_utilization(schedule, f"{output_dir}/room_utilization.png")),
            ("time_distribution.png",
             lambda: self.plot_time_distribution(schedule, f"{output_dir}/time_distribution.png")),
        ]
        
        for chart_name, chart_func in charts:
            try:
                chart_func()
                print(f"  ✓ Generated {chart_name}")
            except Exception as e:
                print(f"  ✗ Failed to generate {chart_name}: {str(e)}")
