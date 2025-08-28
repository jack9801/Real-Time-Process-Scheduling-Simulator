# generator_utils.py
import tkinter as tk
from tkinter import ttk, messagebox
import numpy as np

def create_generator_panel(parent_frame, generate_callback):
    """
    Creates and returns the UI frame for the random process generator.
    - parent_frame: The tkinter frame this panel will be placed in.
    - generate_callback: The function to call when the "Generate" button is clicked.
    """
    gen_panel = ttk.LabelFrame(parent_frame, text="3. Random Process Generator", padding="10")
    
    # --- UI Variables ---
    gen_num_procs = tk.IntVar(value=5)
    gen_arrival_mu = tk.DoubleVar(value=5.0)
    gen_arrival_sigma = tk.DoubleVar(value=2.0)
    gen_cpu_mu = tk.DoubleVar(value=6.0)
    gen_cpu_sigma = tk.DoubleVar(value=2.0)
    gen_io_mu = tk.DoubleVar(value=8.0)
    gen_io_sigma = tk.DoubleVar(value=3.0)
    gen_priority_lambda = tk.DoubleVar(value=5.0)

    # --- UI Layout ---
    ttk.Label(gen_panel, text="Num Processes:").grid(row=0, column=0, sticky="w", pady=2)
    ttk.Entry(gen_panel, textvariable=gen_num_procs, width=10).grid(row=0, column=1, sticky="w")

    ttk.Label(gen_panel, text="Arrival (μ, σ):").grid(row=1, column=0, sticky="w", pady=2)
    ttk.Entry(gen_panel, textvariable=gen_arrival_mu, width=10).grid(row=1, column=1, sticky="w")
    ttk.Entry(gen_panel, textvariable=gen_arrival_sigma, width=10).grid(row=1, column=2, sticky="w")
    
    ttk.Label(gen_panel, text="CPU Burst (μ, σ):").grid(row=2, column=0, sticky="w", pady=2)
    ttk.Entry(gen_panel, textvariable=gen_cpu_mu, width=10).grid(row=2, column=1, sticky="w")
    ttk.Entry(gen_panel, textvariable=gen_cpu_sigma, width=10).grid(row=2, column=2, sticky="w")

    ttk.Label(gen_panel, text="I/O Burst (μ, σ):").grid(row=3, column=0, sticky="w", pady=2)
    ttk.Entry(gen_panel, textvariable=gen_io_mu, width=10).grid(row=3, column=1, sticky="w")
    ttk.Entry(gen_panel, textvariable=gen_io_sigma, width=10).grid(row=3, column=2, sticky="w")

    ttk.Label(gen_panel, text="Priority (λ):").grid(row=4, column=0, sticky="w", pady=2)
    ttk.Entry(gen_panel, textvariable=gen_priority_lambda, width=10).grid(row=4, column=1, sticky="w")

    # --- Generate Button ---
    # The button calls the provided callback with the current UI values
    ttk.Button(gen_panel, text="Generate & Add Processes", 
               command=lambda: generate_callback({
                   "num_procs": gen_num_procs.get(),
                   "arrival_mu": gen_arrival_mu.get(), "arrival_sigma": gen_arrival_sigma.get(),
                   "cpu_mu": gen_cpu_mu.get(), "cpu_sigma": gen_cpu_sigma.get(),
                   "io_mu": gen_io_mu.get(), "io_sigma": gen_io_sigma.get(),
                   "priority_lambda": gen_priority_lambda.get()
               })).grid(row=5, columnspan=3, pady=10)
               
    return gen_panel

def generate_random_processes(params):
    """
    Generates a list of random processes based on the given parameters.
    Returns a list of dictionaries, where each dictionary represents a process.
    """
    try:
        num_procs = params["num_procs"]
        # Generate all random values at once using numpy for efficiency
        arrivals = np.abs(np.random.normal(params["arrival_mu"], params["arrival_sigma"], num_procs))
        priorities = np.random.poisson(params["priority_lambda"], num_procs)

        process_list = []
        for i in range(num_procs):
            # For each process, generate a random number of bursts
            num_cpu_bursts = np.random.randint(1, 4) # 1 to 3 CPU bursts
            bursts = []
            for j in range(num_cpu_bursts):
                cpu_burst = max(1, int(np.abs(np.random.normal(params["cpu_mu"], params["cpu_sigma"]))))
                bursts.append(cpu_burst)
                if j < num_cpu_bursts - 1: # Add an I/O burst if it's not the last CPU burst
                    io_burst = max(1, int(np.abs(np.random.normal(params["io_mu"], params["io_sigma"]))))
                    bursts.append(io_burst)
            
            process_list.append({
                "arrival": arrivals[i],
                "bursts": bursts,
                "priority": int(priorities[i])
            })
        return process_list

    except Exception as e:
        messagebox.showerror("Generation Error", f"Could not generate processes: {e}")
        return []
