"""
GUI Implementation for SLA Scheduling System
Real-time visualization and runtime controls
"""

import tkinter as tk
from tkinter import ttk, messagebox
import threading
import json
from datetime import datetime
from config import Config
from genetic_algorithm import GeneticAlgorithm
from output_manager import OutputManager
from utils import ConstraintValidator, ScheduleAnalyzer

# Matplotlib disabled due to macOS compatibility issues
MATPLOTLIB_AVAILABLE = False


class SchedulingGUI:
    """Main GUI application for SLA scheduling"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("SLA Scheduling - Genetic Algorithm")
        self.root.geometry("1600x900")
        
        self.config = Config()
        self.ga = None
        self.running = False
        self.paused = False
        self.ga_thread = None
        
        self.fitness_history = []
        self.constraint_history = []
        self.mutation_rate_history = []
        
        self._setup_ui()
    
    def _setup_ui(self):
        """Setup the user interface"""
        # Create main notebook for tabs
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Create tabs
        self._create_control_tab()
        self._create_fitness_tab()
        self._create_constraints_tab()
        self._create_schedule_tab()
        self._create_statistics_tab()
    
    def _create_control_tab(self):
        """Create the control and settings tab"""
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Control Panel")
        
        # Settings frame
        settings_frame = ttk.LabelFrame(frame, text="Algorithm Settings", padding=10)
        settings_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Population size
        ttk.Label(settings_frame, text="Population Size:").grid(row=0, column=0, sticky=tk.W)
        self.pop_size_var = tk.IntVar(value=self.config.POPULATION_SIZE)
        ttk.Spinbox(settings_frame, from_=50, to=500, textvariable=self.pop_size_var, width=10).grid(row=0, column=1)
        
        # Mutation rate
        ttk.Label(settings_frame, text="Initial Mutation Rate:").grid(row=1, column=0, sticky=tk.W)
        self.mut_rate_var = tk.DoubleVar(value=self.config.INITIAL_MUTATION_RATE)
        ttk.Spinbox(settings_frame, from_=0.001, to=0.1, increment=0.001, textvariable=self.mut_rate_var, width=10).grid(row=1, column=1)
        
        # Min generations
        ttk.Label(settings_frame, text="Minimum Generations:").grid(row=2, column=0, sticky=tk.W)
        self.gen_var = tk.IntVar(value=self.config.MIN_GENERATIONS)
        ttk.Spinbox(settings_frame, from_=10, to=500, textvariable=self.gen_var, width=10).grid(row=2, column=1)
        
        # Improvement threshold
        ttk.Label(settings_frame, text="Improvement Threshold (%):").grid(row=3, column=0, sticky=tk.W)
        self.threshold_var = tk.DoubleVar(value=self.config.IMPROVEMENT_THRESHOLD * 100)
        ttk.Spinbox(settings_frame, from_=0.1, to=10, increment=0.1, textvariable=self.threshold_var, width=10).grid(row=3, column=1)
        
        # Control buttons frame
        control_frame = ttk.LabelFrame(frame, text="Controls", padding=10)
        control_frame.pack(fill=tk.X, padx=10, pady=10)
        
        button_frame = ttk.Frame(control_frame)
        button_frame.pack(fill=tk.X)
        
        self.start_btn = ttk.Button(button_frame, text="Start Algorithm", command=self._start_algorithm)
        self.start_btn.pack(side=tk.LEFT, padx=5)
        
        self.pause_btn = ttk.Button(button_frame, text="Pause", command=self._pause_algorithm, state=tk.DISABLED)
        self.pause_btn.pack(side=tk.LEFT, padx=5)
        
        self.stop_btn = ttk.Button(button_frame, text="Stop", command=self._stop_algorithm, state=tk.DISABLED)
        self.stop_btn.pack(side=tk.LEFT, padx=5)
        
        # Status frame
        status_frame = ttk.LabelFrame(frame, text="Status", padding=10)
        status_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.status_text = tk.Text(status_frame, height=15, width=60, wrap=tk.WORD)
        self.status_text.pack(fill=tk.BOTH, expand=True)
        
        scrollbar = ttk.Scrollbar(status_frame, command=self.status_text.yview)
        self.status_text.config(yscrollcommand=scrollbar.set)
        
        self._log_status("Ready to start algorithm. Configure settings and click 'Start Algorithm'")
    
    def _create_fitness_tab(self):
        """Create the fitness visualization tab"""
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Fitness Charts")
        
        if MATPLOTLIB_AVAILABLE:
            self.fitness_figure = Figure(figsize=(12, 6), dpi=100)
            self.fitness_canvas = FigureCanvasTkAgg(self.fitness_figure, master=frame)
            self.fitness_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        else:
            label = ttk.Label(frame, text="Matplotlib not available.\nCharts will be saved as PNG files instead.", 
                             justify=tk.CENTER)
            label.pack(fill=tk.BOTH, expand=True)
    
    def _create_constraints_tab(self):
        """Create the constraint violations tab"""
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Constraint Analysis")
        
        # Create two columns
        left_frame = ttk.Frame(frame)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        right_frame = ttk.Frame(frame)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Violations chart
        if MATPLOTLIB_AVAILABLE:
            self.violations_figure = Figure(figsize=(6, 5), dpi=100)
            self.violations_canvas = FigureCanvasTkAgg(self.violations_figure, master=left_frame)
            self.violations_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        else:
            label = ttk.Label(left_frame, text="Charts will be generated\nas PNG files")
            label.pack(fill=tk.BOTH, expand=True)
        
        # Statistics text
        stats_frame = ttk.LabelFrame(right_frame, text="Violation Statistics", padding=10)
        stats_frame.pack(fill=tk.BOTH, expand=True)
        
        self.constraints_text = tk.Text(stats_frame, height=20, width=40, wrap=tk.WORD)
        self.constraints_text.pack(fill=tk.BOTH, expand=True)
    
    def _create_schedule_tab(self):
        """Create the schedule display tab"""
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Current Schedule")
        
        # Schedule text display
        schedule_frame = ttk.LabelFrame(frame, text="Best Schedule So Far", padding=10)
        schedule_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        scrollbar = ttk.Scrollbar(schedule_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.schedule_text = tk.Text(schedule_frame, height=25, width=100, yscrollcommand=scrollbar.set, wrap=tk.WORD)
        self.schedule_text.pack(fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.schedule_text.yview)
    
    def _create_statistics_tab(self):
        """Create the statistics tab"""
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Statistics")
        
        # Create two columns
        left_frame = ttk.Frame(frame)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        right_frame = ttk.Frame(frame)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Course load chart
        if MATPLOTLIB_AVAILABLE:
            self.courseload_figure = Figure(figsize=(6, 5), dpi=100)
            self.courseload_canvas = FigureCanvasTkAgg(self.courseload_figure, master=left_frame)
            self.courseload_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
            
            # Room utilization chart
            self.utilization_figure = Figure(figsize=(6, 5), dpi=100)
            self.utilization_canvas = FigureCanvasTkAgg(self.utilization_figure, master=right_frame)
            self.utilization_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        else:
            left_label = ttk.Label(left_frame, text="Course Load Chart\n(PNG export available)")
            left_label.pack(fill=tk.BOTH, expand=True)
            
            right_label = ttk.Label(right_frame, text="Room Utilization Chart\n(PNG export available)")
            right_label.pack(fill=tk.BOTH, expand=True)
    
    def _start_algorithm(self):
        """Start the genetic algorithm in a separate thread"""
        if self.running:
            messagebox.showwarning("Warning", "Algorithm is already running")
            return
        
        # Update config from UI
        self.config.POPULATION_SIZE = self.pop_size_var.get()
        self.config.INITIAL_MUTATION_RATE = self.mut_rate_var.get()
        self.config.MIN_GENERATIONS = self.gen_var.get()
        self.config.IMPROVEMENT_THRESHOLD = self.threshold_var.get() / 100
        
        self.running = True
        self.paused = False
        self._log_status("Starting genetic algorithm...\n")
        
        # Disable/enable buttons
        self.start_btn.config(state=tk.DISABLED)
        self.pause_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.NORMAL)
        
        # Start algorithm in separate thread
        self.ga_thread = threading.Thread(target=self._run_algorithm_thread, daemon=True)
        self.ga_thread.start()
    
    def _run_algorithm_thread(self):
        """Run the algorithm in a separate thread"""
        try:
            self.ga = GeneticAlgorithm(self.config)
            self._log_status(f"Population Size: {self.config.POPULATION_SIZE}\n")
            self._log_status(f"Mutation Rate: {self.config.INITIAL_MUTATION_RATE}\n")
            self._log_status("-" * 60 + "\n")
            
            # Initialize population
            self.ga._initialize_population()
            
            # Main loop
            generation = 0
            while self.running:
                if self.paused:
                    continue
                
                # Evaluate fitness
                self.ga._evaluate_population()
                
                # Record metrics
                gen_metrics = self.ga._get_generation_metrics()
                self.fitness_history.append(gen_metrics)
                self.mutation_rate_history.append(self.ga.mutation_rate)
                
                # Update UI
                if generation % 5 == 0 or generation < 10:
                    msg = (f"Gen {generation}: Best={gen_metrics['best']:.4f}, "
                           f"Avg={gen_metrics['average']:.4f}, "
                           f"MR={self.ga.mutation_rate:.6f}\n")
                    self.status_text.insert(tk.END, msg)
                    self.status_text.see(tk.END)
                    self.root.update()
                
                # Update charts
                if generation % 10 == 0:
                    self._update_fitness_chart()
                
                # Check termination
                generation += 1
                if generation >= self.config.MIN_GENERATIONS:
                    if gen_metrics['improvement'] < self.config.IMPROVEMENT_THRESHOLD * 100:
                        self._log_status(f"\nConverged after {generation} generations\n")
                        break
                    elif generation % 50 == 0:
                        self.ga._adjust_mutation_rate()
                
                # Selection and reproduction
                new_population = self.ga._selection_and_reproduction()
                self.ga._mutate_population(new_population)
                
                # Elitism
                best_idx = self.ga.fitness_scores.index(max(self.ga.fitness_scores))
                self.ga.population = [self.ga.population[best_idx]] + new_population[:-1]
            
            # Final results
            if self.running:
                self._finalize_results()
        
        except Exception as e:
            self._log_status(f"\nError: {str(e)}\n")
        finally:
            self.running = False
            self.start_btn.config(state=tk.NORMAL)
            self.pause_btn.config(state=tk.DISABLED)
            self.stop_btn.config(state=tk.DISABLED)
    
    def _pause_algorithm(self):
        """Pause/resume the algorithm"""
        self.paused = not self.paused
        status = "Paused" if self.paused else "Resumed"
        self._log_status(f"\nAlgorithm {status}\n")
        self.pause_btn.config(text="Resume" if self.paused else "Pause")
    
    def _stop_algorithm(self):
        """Stop the algorithm"""
        self.running = False
        self._log_status("\nAlgorithm stopped by user\n")
    
    def _finalize_results(self):
        """Finalize and display results"""
        if not self.fitness_history:
            return
        
        best_idx = self.ga.fitness_scores.index(max(self.ga.fitness_scores))
        best_schedule = self.ga.population[best_idx]
        
        # Update all visualizations
        self._update_fitness_chart()
        self._update_constraint_violations(best_schedule)
        self._update_schedule_display(best_schedule)
        self._update_statistics(best_schedule)
        
        # Save results
        self._save_results(best_schedule)
        
        self._log_status("\n" + "="*60)
        self._log_status(f"Final Best Fitness: {max(self.ga.fitness_scores):.4f}")
        self._log_status(f"Generations: {len(self.fitness_history)}")
        self._log_status("="*60)
    
    def _update_fitness_chart(self):
        """Update fitness visualization"""
        if not MATPLOTLIB_AVAILABLE:
            return
            
        self.fitness_figure.clear()
        ax = self.fitness_figure.add_subplot(111)
        
        generations = list(range(len(self.fitness_history)))
        best_fitness = [m['best'] for m in self.fitness_history]
        avg_fitness = [m['average'] for m in self.fitness_history]
        worst_fitness = [m['worst'] for m in self.fitness_history]
        
        ax.plot(generations, best_fitness, label='Best', color='green', linewidth=2)
        ax.plot(generations, avg_fitness, label='Average', color='blue', linewidth=2)
        ax.plot(generations, worst_fitness, label='Worst', color='red', linewidth=2)
        
        ax.set_xlabel('Generation')
        ax.set_ylabel('Fitness Score')
        ax.set_title('Fitness Over Generations')
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        self.fitness_figure.tight_layout()
        self.fitness_canvas.draw()
    
    def _update_constraint_violations(self, schedule):
        """Update constraint violation visualization"""
        validator = ConstraintValidator(self.config)
        
        room_conflicts = len(validator.get_room_conflicts(schedule))
        room_violations = len(validator.get_room_violations(schedule))
        loads, time_loads = validator.get_facilitator_loads(schedule)
        
        facilitator_overload = sum(1 for f, load in loads.items() 
                                   if (load > 4 and f != "Tyler") or (f == "Tyler" and load > 5))
        
        # Bar chart
        if MATPLOTLIB_AVAILABLE:
            self.violations_figure.clear()
            ax = self.violations_figure.add_subplot(111)
            
            violations = [room_conflicts, room_violations, facilitator_overload]
            categories = ['Room Conflicts', 'Room Size Issues', 'Facilitator Overload']
            
            bars = ax.bar(categories, violations, color=['red', 'orange', 'yellow'])
            ax.set_ylabel('Count')
            ax.set_title('Constraint Violations')
            ax.set_ylim(0, max(violations) + 2 if violations else 5)
            
            # Add value labels on bars
            for bar, val in zip(bars, violations):
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height,
                       f'{int(val)}', ha='center', va='bottom')
            
            self.violations_figure.tight_layout()
            self.violations_canvas.draw()
        
        # Update statistics text
        stats_text = f"""
Violation Summary (Best Schedule):

Room Conflicts: {room_conflicts}
  - Activities in same room at same time

Room Size Violations: {room_violations}
  - Too small or too large

Facilitator Overload: {facilitator_overload}
  - Exceeding workload limits

Total Violations: {room_conflicts + room_violations + facilitator_overload}

Facilitator Workload:
"""
        for facilitator, load in sorted(loads.items()):
            status = "OK" if load <= 4 or (facilitator == "Tyler" and load <= 5) else "OVERLOAD"
            stats_text += f"  {facilitator}: {load} activities [{status}]\n"
        
        self.constraints_text.config(state=tk.NORMAL)
        self.constraints_text.delete('1.0', tk.END)
        self.constraints_text.insert(tk.END, stats_text)
        self.constraints_text.config(state=tk.DISABLED)
    
    def _update_schedule_display(self, schedule):
        """Update schedule display"""
        schedule_by_time = {}
        for activity_name, assignment in schedule.items():
            time = assignment['time']
            if time not in schedule_by_time:
                schedule_by_time[time] = []
            schedule_by_time[time].append((activity_name, assignment))
        
        display_text = "SCHEDULE BY TIME SLOT\n"
        display_text += "=" * 80 + "\n"
        display_text += f"{'Time':<10} {'Activity':<12} {'Room':<15} {'Facilitator':<12}\n"
        display_text += "-" * 80 + "\n"
        
        for time in self.config.TIMES:
            if time in schedule_by_time:
                for activity_name, assignment in schedule_by_time[time]:
                    display_text += (f"{time:<10} {activity_name:<12} "
                                    f"{assignment['room']:<15} {assignment['facilitator']:<12}\n")
        
        self.schedule_text.config(state=tk.NORMAL)
        self.schedule_text.delete('1.0', tk.END)
        self.schedule_text.insert(tk.END, display_text)
        self.schedule_text.config(state=tk.DISABLED)
    
    def _update_statistics(self, schedule):
        """Update statistics visualizations"""
        if not MATPLOTLIB_AVAILABLE:
            return
        
        analyzer = ScheduleAnalyzer(self.config)
        
        # Course load
        facilitator_stats = analyzer.get_facilitator_stats(schedule)
        facilitators = list(facilitator_stats.keys())
        loads = [facilitator_stats[f]['total_activities'] for f in facilitators]
        
        self.courseload_figure.clear()
        ax = self.courseload_figure.add_subplot(111)
        bars = ax.barh(facilitators, loads, color='skyblue')
        ax.set_xlabel('Number of Activities')
        ax.set_title('Facilitator Course Load')
        
        for bar, load in zip(bars, loads):
            width = bar.get_width()
            ax.text(width, bar.get_y() + bar.get_height()/2.,
                   f'{int(load)}', ha='left', va='center')
        
        self.courseload_figure.tight_layout()
        self.courseload_canvas.draw()
        
        # Room utilization
        utilization = analyzer.get_utilization_stats(schedule)
        rooms = list(utilization.keys())
        percentages = []
        
        for room in rooms:
            capacity = utilization[room]['capacity']
            enrollment = utilization[room]['total_enrollment']
            pct = (enrollment / capacity * 100) if capacity > 0 else 0
            percentages.append(pct)
        
        self.utilization_figure.clear()
        ax = self.utilization_figure.add_subplot(111)
        
        colors = ['green' if 75 <= p <= 100 else 'orange' if 50 <= p < 75 else 'red' 
                  for p in percentages]
        
        wedges, texts, autotexts = ax.pie(percentages, labels=rooms, autopct='%1.1f%%',
                                           colors=colors, startangle=90)
        ax.set_title('Room Utilization')
        
        self.utilization_figure.tight_layout()
        self.utilization_canvas.draw()
    
    def _save_results(self, schedule):
        """Save results to files"""
        output_manager = OutputManager()
        
        # Save fitness history
        output_manager.export_fitness_to_csv(self.fitness_history)
        
        # Save mutation rate history
        self._save_mutation_rate_log()
        
        # Save timestamped best fitness log
        self._save_timestamped_log()
    
    def _save_mutation_rate_log(self):
        """Save mutation rate tracker"""
        filename = f"mutation_rate_tracker_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        data = {
            'mutation_rates': self.mutation_rate_history,
            'generations': list(range(len(self.mutation_rate_history)))
        }
        
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)
        
        self._log_status(f"Mutation rate history saved to: {filename}\n")
    
    def _save_timestamped_log(self):
        """Save timestamped best fitness log"""
        filename = "schedule_log.txt"
        
        with open(filename, 'a') as f:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            best_fitness = max(self.ga.fitness_scores)
            f.write(f"[{timestamp}] Final Best Fitness = {best_fitness:.4f} "
                   f"(Generations: {len(self.fitness_history)})\n")
        
        self._log_status(f"Timestamped log saved to: {filename}\n")
    
    def _log_status(self, message):
        """Log message to status text"""
        self.status_text.config(state=tk.NORMAL)
        self.status_text.insert(tk.END, message)
        self.status_text.see(tk.END)
        self.status_text.config(state=tk.DISABLED)


def main():
    """Main entry point for GUI"""
    root = tk.Tk()
    gui = SchedulingGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
