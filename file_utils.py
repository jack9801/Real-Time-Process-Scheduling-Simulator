# file_utils.py
import tkinter as tk
from tkinter import filedialog, messagebox
from process import Process

def load_processes_from_file(app):
    """
    Opens a file dialog for the user to select a workload file.
    Parses the file and loads the processes into the application.
    The file format should be:
    Arrival_Time Priority CPU_Burst,IO_Burst,CPU_Burst,...
    Example:
    0.0 5 5,3,4
    2.0 3 2,8,2
    """
    filepath = filedialog.askopenfilename(
        title="Open Workload File",
        filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")]
    )
    if not filepath:
        return # User cancelled the dialog

    if messagebox.askyesno("Confirm", "This will clear all current processes. Are you sure?"):
        app.clear_all()
        try:
            with open(filepath, 'r') as f:
                for line in f:
                    line = line.strip()
                    if not line or line.startswith('#'): # Skip empty lines or comments
                        continue
                    
                    parts = line.split()
                    arrival = float(parts[0])
                    priority = int(parts[1])
                    bursts = [int(b.strip()) for b in parts[2].split(',')]
                    
                    # Add the loaded process to the app's state
                    app.add_process(arrival, bursts, priority)
        except Exception as e:
            messagebox.showerror("File Read Error", f"Could not parse the file.\nPlease ensure it is in the correct format.\n\nError: {e}")

def save_metrics_to_file(finished_procs, algorithm_name, quantum):
    """
    Opens a file dialog for the user to save the simulation results.
    Writes the performance metrics to the selected file.
    """
    if not finished_procs:
        messagebox.showwarning("No Data", "No simulation results to save.")
        return

    filepath = filedialog.asksaveasfilename(
        title="Save Results As",
        defaultextension=".txt",
        filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")]
    )
    if not filepath:
        return # User cancelled the dialog

    try:
        with open(filepath, 'w') as f:
            f.write(f"Simulation Results for Algorithm: {algorithm_name}\n")
            if "RR" in algorithm_name or "MLQ" in algorithm_name:
                f.write(f"Quantum: {quantum}\n")
            f.write("="*40 + "\n\n")

            total_ta = 0
            total_wait = 0
            for proc in sorted(finished_procs, key=lambda p: p.pid):
                total_ta += proc.turnaround_time
                total_wait += proc.wait_time
                f.write(f"Process {proc.pid}:\n")
                f.write(f"  Turnaround Time: {proc.turnaround_time:.2f}\n")
                f.write(f"  Waiting Time:    {proc.wait_time:.2f}\n\n")
            
            avg_ta = total_ta / len(finished_procs)
            avg_wait = total_wait / len(finished_procs)
            
            f.write("="*40 + "\n")
            f.write("Summary:\n")
            f.write(f"  Average Turnaround Time: {avg_ta:.2f}\n")
            f.write(f"  Average Waiting Time:    {avg_wait:.2f}\n")
        
        messagebox.showinfo("Success", f"Results successfully saved to\n{filepath}")
    except Exception as e:
        messagebox.showerror("File Write Error", f"Could not save the results.\n\nError: {e}")

