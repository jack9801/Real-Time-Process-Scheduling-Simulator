import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import copy
import numpy as np

# --- Import local modules ---
from process import Process
from algorithms.fcfs import schedule_fcfs
from algorithms.hpf import schedule_hpf
from algorithms.rr import schedule_rr
from algorithms.srtn import schedule_srtn
from algorithms.mlq import schedule_mlq
from generator_utils import create_generator_panel, generate_random_processes
from file_utils import load_processes_from_file, save_metrics_to_file

class AdvancedSchedulerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Advanced OS Process & I/O Scheduler")
        self.root.geometry("1400x900")
        
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure("TButton", padding=6, relief="flat", background="#e1e1e1")
        style.configure("Treeview.Heading", font=('Calibri', 11,'bold'))
        style.configure("Accent.TButton", foreground="white", background="#0078D7", font=('Calibri', 10, 'bold'))
        style.configure("Big.TLabel", font=('Calibri', 14, 'bold'))
        style.configure("Status.TLabel", font=('Calibri', 11, 'italic'))

        self.processes = {}
        self.process_id_counter = 1
        self.finished_procs = []

        self.control_frame = ttk.Frame(root, padding="10", width=450)
        self.control_frame.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)
        self.control_frame.pack_propagate(False)

        self.results_frame = ttk.Frame(root, padding="10")
        self.results_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self._create_ui_components()

    def _create_ui_components(self):
        self._create_simulation_controls()
        self._create_process_management_panel()
        self._create_gantt_chart_panel()
        self._create_metrics_panel()

    def _create_simulation_controls(self):
        panel = ttk.LabelFrame(self.control_frame, text="1. Simulation Controls", padding="10")
        panel.pack(fill=tk.X, pady=10, ipady=5)
        
        ttk.Label(panel, text="Algorithm:").grid(row=0, column=0, sticky="w", pady=3)
        self.algo_var = tk.StringVar()
        algos = ["FCFS", "HPF", "RR", "SRTN", "MLQ"]
        self.algo_menu = ttk.OptionMenu(panel, self.algo_var, algos[0], *algos)
        self.algo_menu.grid(row=0, column=1, sticky="ew", pady=3, padx=5)

        ttk.Label(panel, text="Quantum:").grid(row=1, column=0, sticky="w", pady=3)
        self.quantum_var = tk.IntVar(value=4)
        ttk.Entry(panel, textvariable=self.quantum_var, width=10).grid(row=1, column=1, sticky="w", pady=3, padx=5)
        
        self.run_button = ttk.Button(panel, text="Run Simulation", command=self.run_simulation, style="Accent.TButton")
        self.run_button.grid(row=2, columnspan=2, pady=15)
        panel.columnconfigure(1, weight=1)

    def _create_process_management_panel(self):
        panel = ttk.LabelFrame(self.control_frame, text="2. Process Management", padding="10")
        # --- THE FIX: Make the main panel expandable ---
        panel.pack(fill=tk.BOTH, expand=True, pady=10)

        file_frame = ttk.Frame(panel)
        file_frame.pack(fill=tk.X, pady=(0, 10))
        ttk.Button(file_frame, text="Load from File", command=self.load_from_file).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)
        ttk.Button(file_frame, text="Save Results", command=self.save_results).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)

        manual_frame = ttk.LabelFrame(panel, text="Add Process Manually", padding=5)
        manual_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(manual_frame, text="Arrival Time:").grid(row=0, column=0, sticky="w", padx=5, pady=2)
        self.arrival_var = tk.DoubleVar(value=0.0)
        ttk.Entry(manual_frame, textvariable=self.arrival_var, width=10).grid(row=0, column=1, sticky="w", padx=5, pady=2)
        ttk.Label(manual_frame, text="Priority:").grid(row=1, column=0, sticky="w", padx=5, pady=2)
        self.priority_var = tk.IntVar(value=5)
        ttk.Entry(manual_frame, textvariable=self.priority_var, width=10).grid(row=1, column=1, sticky="w", padx=5, pady=2)
        burst_frame = ttk.LabelFrame(manual_frame, text="CPU / I/O Burst Sequence (e.g., 5,3,2)", padding=5)
        burst_frame.grid(row=2, columnspan=2, sticky="ew", pady=5, padx=5)
        self.bursts_var = tk.StringVar(value="5,3,4")
        ttk.Entry(burst_frame, textvariable=self.bursts_var).pack(fill=tk.X)
        ttk.Button(manual_frame, text="Add Process", command=self.add_process_from_ui).grid(row=3, columnspan=2, sticky="ew", pady=5, padx=5)

        generator_panel = create_generator_panel(panel, self.handle_generate_processes)
        generator_panel.pack(fill=tk.X, pady=5)

        table_frame = ttk.LabelFrame(panel, text="Current Process Workload", padding="10")
        # --- THE FIX: Make the table frame expandable ---
        table_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        self.tree = ttk.Treeview(table_frame, columns=("ID", "Arrival", "Bursts", "Priority"), show="headings")
        self.tree.heading("ID", text="ID"); self.tree.column("ID", width=40, anchor="center")
        self.tree.heading("Arrival", text="Arrival"); self.tree.column("Arrival", width=60, anchor="center")
        self.tree.heading("Bursts", text="Burst Sequence"); self.tree.column("Bursts", width=200)
        self.tree.heading("Priority", text="Priority"); self.tree.column("Priority", width=60, anchor="center")
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        ttk.Button(panel, text="Clear All Processes", command=self.clear_all).pack(fill=tk.X, pady=(10,0), side=tk.BOTTOM)

    def _create_gantt_chart_panel(self):
        panel = ttk.LabelFrame(self.results_frame, text="Gantt Chart Visualization", padding="10")
        panel.pack(fill=tk.BOTH, expand=True)
        self.fig = plt.Figure(figsize=(8, 4), dpi=100)
        self.ax = self.fig.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.fig, master=panel)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        self.ax.set_title("Ready to Simulate")

    def _create_metrics_panel(self):
        panel = ttk.LabelFrame(self.results_frame, text="Performance Metrics", padding="10")
        panel.pack(fill=tk.X, pady=10)
        self.metrics_text = tk.Text(panel, height=10, wrap=tk.WORD, font=('Courier New', 10))
        self.metrics_text.pack(fill=tk.X)
        self.metrics_text.insert(tk.END, "Results will be shown here.")
        self.metrics_text.config(state=tk.DISABLED)

    def load_from_file(self):
        load_processes_from_file(self)

    def save_results(self):
        save_metrics_to_file(self.finished_procs, self.algo_var.get(), self.quantum_var.get())

    def handle_generate_processes(self, params):
        if messagebox.askyesno("Confirm", "This will clear all current processes. Are you sure?"):
            self.clear_all()
            process_list = generate_random_processes(params)
            for proc_data in process_list:
                self.add_process(proc_data["arrival"], proc_data["bursts"], proc_data["priority"])

    def add_process(self, arrival, bursts, priority):
        pid = self.process_id_counter
        self.processes[pid] = Process(pid, arrival, bursts, priority)
        self.tree.insert("", "end", values=(pid, f"{arrival:.1f}", str(bursts), priority))
        self.process_id_counter += 1

    def add_process_from_ui(self):
        try:
            arrival = self.arrival_var.get()
            bursts_str = self.bursts_var.get().split(',')
            bursts = [int(b.strip()) for b in bursts_str if b.strip()]
            if not bursts or not all(isinstance(b, int) and b > 0 for b in bursts):
                raise ValueError("Bursts must be a comma-separated list of positive integers.")
            if len(bursts) % 2 == 0:
                 bursts.pop()
            priority = self.priority_var.get()
            self.add_process(arrival, bursts, priority)
        except Exception as e:
            messagebox.showerror("Invalid Input", str(e))

    def clear_all(self):
        self.processes.clear()
        for item in self.tree.get_children():
            self.tree.delete(item)
        self.process_id_counter = 1
        self.finished_procs = []

    def clear_workspace(self):
        """Clears all processes and resets the result displays."""
        if messagebox.askyesno("Confirm Clear", "Are you sure you want to clear the entire workspace?"):
            self.clear_all()
            # Clear the graph
            self.ax.clear()
            self.ax.set_title("Ready to Simulate")
            self.ax.grid(False)
            self.canvas.draw()
            # Clear the metrics text
            self.metrics_text.config(state=tk.NORMAL)
            self.metrics_text.delete("1.0", tk.END)
            self.metrics_text.insert(tk.END, "Workspace cleared. Add new processes to begin.")
            self.metrics_text.config(state=tk.DISABLED)

    def run_simulation(self):
        if not self.processes:
            messagebox.showerror("Error", "Please add at least one process.")
            return

        process_list = copy.deepcopy(list(self.processes.values()))
        algorithm = self.algo_var.get()
        gantt_chart, finished_procs = [], []

        if algorithm == "FCFS":
            gantt_chart, finished_procs = schedule_fcfs(process_list)
        elif algorithm == "HPF":
            gantt_chart, finished_procs = schedule_hpf(process_list)
        elif algorithm == "RR":
            quantum = self.quantum_var.get()
            gantt_chart, finished_procs = schedule_rr(process_list, quantum)
        elif algorithm == "SRTN":
            gantt_chart, finished_procs = schedule_srtn(process_list)
        elif algorithm == "MLQ":
            quantum = self.quantum_var.get()
            gantt_chart, finished_procs = schedule_mlq(process_list, quantum)
        
        self.finished_procs = finished_procs
        self.display_results(gantt_chart, self.finished_procs)

    def display_results(self, gantt_chart, finished_procs):
        self.ax.clear()
        pids = sorted(self.processes.keys())
        if not pids: return
        
        y_ticks = range(len(pids))
        self.ax.set_yticks(y_ticks)
        self.ax.set_yticklabels([f"P{pid}" for pid in pids])
        self.ax.set_ylim(-1, len(pids))
        
        colors = {'CPU': 'tab:blue', 'IO': 'tab:orange', 'IDLE': 'white'}
        legend_handles = [plt.Rectangle((0,0),1,1, color=colors[state]) for state in ['CPU', 'IO']]
        
        for entry in gantt_chart:
            if entry['pid'] == 0: continue
            y_pos = pids.index(entry['pid'])
            duration = entry['end'] - entry['start']
            self.ax.broken_barh([(entry['start'], duration)], (y_pos - 0.4, 0.8), 
                                facecolors=(colors[entry['state']]), edgecolor="black")
            
            self.ax.text(entry['start'] + duration/2, y_pos, f"{entry['start']:.1f}-{entry['end']:.1f}", 
                         ha='center', va='center', color='white', fontsize=8)

        for pid, proc in self.processes.items():
            y_pos = pids.index(pid)
            self.ax.plot(proc.arrival_time, y_pos, 'go', markersize=8, label='Arrival')
            self.ax.vlines(proc.arrival_time, y_pos - 0.5, y_pos + 0.5, color='green', linestyle='--')

        from matplotlib.lines import Line2D
        arrival_handle = Line2D([0], [0], marker='o', color='w', label='Arrival Time',
                                markerfacecolor='green', markersize=10)
        legend_handles.append(arrival_handle)
        
        self.ax.legend(handles=legend_handles, labels=['CPU Burst', 'I/O Burst', 'Arrival Time'], loc='upper right')
        self.ax.set_title("Process State Gantt Chart (CPU & I/O)")
        self.ax.set_xlabel("Time")
        self.ax.set_ylabel("Process ID")
        self.ax.grid(True, axis='x', linestyle='--', linewidth=0.5)
        self.canvas.draw()
        
        self.metrics_text.config(state=tk.NORMAL)
        self.metrics_text.delete("1.0", tk.END)
        total_ta = 0; total_wait = 0
        if not finished_procs:
            self.metrics_text.insert(tk.END, "Simulation did not complete all processes.")
            self.metrics_text.config(state=tk.DISABLED)
            return
            
        for proc in sorted(finished_procs, key=lambda p: p.pid):
            total_ta += proc.turnaround_time
            total_wait += proc.wait_time
            self.metrics_text.insert(tk.END, f"P{proc.pid} | Turnaround: {proc.turnaround_time:.1f}, Wait: {proc.wait_time:.1f}\n")
        
        avg_ta = total_ta / len(finished_procs)
        avg_wait = total_wait / len(finished_procs)
        self.metrics_text.insert(tk.END, f"\n{'='*40}\n")
        self.metrics_text.insert(tk.END, f"Average Turnaround Time: {avg_ta:.2f}\n")
        self.metrics_text.insert(tk.END, f"Average Waiting Time:    {avg_wait:.2f}\n")
        self.metrics_text.config(state=tk.DISABLED)

if __name__ == "__main__":
    root = tk.Tk()
    app = AdvancedSchedulerApp(root)
    root.mainloop()
