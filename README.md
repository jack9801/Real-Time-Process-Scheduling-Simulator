
# OS Process & I/O Scheduling Simulator

This project is a desktop application developed in Python that provides a comprehensive, visual simulation of modern operating system scheduling. It models the entire process lifecycle, including CPU execution, I/O blocking, and state transitions, allowing for in-depth analysis and comparison of various scheduling algorithms.

---

## Features

- **Interactive GUI:** A clean and user-friendly interface built with Tkinter for managing processes and controlling the simulation.
- **Dynamic Gantt Chart Visualization:** Real-time Matplotlib Gantt chart visualizes process execution, clearly distinguishing between CPU bursts (blue) and I/O bursts (orange).
- **Multiple Scheduling Algorithms:**
    - First-Come, First-Served (FCFS)
    - Non-Preemptive Highest Priority First (HPF)
    - Round Robin (RR)
    - Preemptive Shortest Remaining Time Next (SRTN)
    - Preemptive Multilevel Queue (MLQ) with a high-priority RR queue and a low-priority FCFS queue
- **Comprehensive Performance Metrics:**
    - Turnaround Time
    - Waiting Time
- **Flexible Workload Management:**
    - Manual Entry: Add processes one by one with custom parameters
    - Random Generation: Generate complex, statistically-based workloads using NumPy (Normal distribution for bursts, Poisson for priorities)
    - File Handling: Save and load process workloads from text files for repeatable experiments

---

## Tech Stack

- **Language:** Python
- **GUI:** Tkinter (via ttk for modern styling)
- **Data Visualization:** Matplotlib
- **Numerical Operations:** NumPy

---

## Project Structure

```text
OS_Scheduler/
├── main.py                 # Main application: GUI and simulation control
├── process.py              # Defines the Process class
├── generator_utils.py      # UI and logic for the random process generator
├── file_utils.py           # Functions for loading and saving files
└── algorithms/
        ├── fcfs.py
        ├── hpf.py
        ├── rr.py
        ├── srtn.py
        └── mlq.py
```

---

## Setup and Usage

### Prerequisites

- Python 3.x
- The following Python libraries: `matplotlib`, `numpy`

### Installation

```bash
git clone https://github.com/jack9801/Real-Time-Process-Scheduling-Simulator
cd OS_Scheduler

# Set up a virtual environment (recommended)
python -m venv venv
# On Windows:
venv\Scripts\activate
# On Unix or MacOS:
source venv/bin/activate

# Install the required packages
pip install matplotlib numpy
```

### Running the Simulator

To launch the application, run the `main.py` file:

```bash
python main.py
```

---

## Workload File Format

To use the "Load from File" feature, create a `.txt` file where each line represents a single process in the following format:

```
Arrival_Time Priority CPU_Burst,IO_Burst,CPU_Burst,...
```

**Example (`workload.txt`):**

```text
# Format: Arrival_Time Priority Burst_Sequence

# A high-priority process
0.0 8 3,5,4

# A low-priority process with more bursts
1.0 2 5,8,1,10,2
```

# Real-Time-Process-Scheduling-Simulator
