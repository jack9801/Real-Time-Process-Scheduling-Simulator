# process.py

class Process:
    """
    A class to represent a single process.
    It encapsulates all the state information needed for the simulation,
    including its state, burst times, and performance metrics.
    """
    def __init__(self, pid, arrival_time, bursts, priority):
        self.pid = pid
        self.arrival_time = arrival_time
        self.bursts = bursts  # e.g., [CPU_BURST, IO_BURST, CPU_BURST, ...]
        self.priority = priority
        
        # State tracking
        self.state = "New"  # Can be New, Ready, Running, Waiting, Terminated
        self.burst_index = 0
        self.remaining_burst_time = bursts[0] if bursts else 0
        
        # Metrics
        self.wait_time = 0
        self.turnaround_time = 0
        self.io_completion_time = -1 # Time when the current I/O will finish
        
        # --- FIX: Add a new attribute to track wait time intervals ---
        self.last_ready_time = 0.0 # Tracks the time a process enters the ready queue

    def __lt__(self, other):
        """Allows processes to be compared, which is useful for priority queues."""
        return self.priority < other.priority

