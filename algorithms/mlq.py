# algorithms/mlq.py
from collections import deque

def schedule_mlq(processes, quantum):
    """
    Correctly implements a Preemptive Multilevel Queue Scheduling algorithm.
    - High-Priority Queue (Priority >= 5): Round Robin (RR)
    - Low-Priority Queue (Priority < 5): First-Come, First-Served (FCFS)
    """
    time = 0.0
    # Create two separate ready queues
    high_priority_q = deque() # RR
    low_priority_q = deque()  # FCFS
    
    waiting_queue = []
    finished_procs = []
    gantt_chart = []
    procs_to_arrive = sorted(processes, key=lambda p: p.arrival_time)
    current_proc = None
    time_slice = 0

    while procs_to_arrive or high_priority_q or low_priority_q or waiting_queue or current_proc:
        # 1. Move all processes that have arrived or finished I/O to the correct ready queue
        while procs_to_arrive and procs_to_arrive[0].arrival_time <= time:
            proc = procs_to_arrive.pop(0)
            if proc.priority >= 5:
                high_priority_q.append(proc)
            else:
                low_priority_q.append(proc)
        
        newly_ready = sorted([p for p in waiting_queue if p.io_completion_time <= time], key=lambda p: p.io_completion_time)
        for proc in newly_ready:
            waiting_queue.remove(proc)
            if proc.priority >= 5:
                high_priority_q.append(proc)
            else:
                low_priority_q.append(proc)

        # 2. Preemption Check: If a high-priority process arrives while a low-priority one is running
        if current_proc and current_proc.priority < 5 and high_priority_q:
            if gantt_chart and gantt_chart[-1]['pid'] == current_proc.pid and gantt_chart[-1]['end'] == -1:
                gantt_chart[-1]['end'] = time
            low_priority_q.appendleft(current_proc) # Put it back at the front of its queue
            current_proc = None

        # 3. Dispatch a new process if the CPU is idle
        if not current_proc:
            if high_priority_q: # Always check high-priority queue first
                current_proc = high_priority_q.popleft()
                time_slice = quantum
                gantt_chart.append({'pid': current_proc.pid, 'state': 'CPU', 'start': time, 'end': -1})
            elif low_priority_q: # Only check low-priority if high is empty
                current_proc = low_priority_q.popleft()
                time_slice = float('inf') # FCFS runs to completion
                gantt_chart.append({'pid': current_proc.pid, 'state': 'CPU', 'start': time, 'end': -1})

        # 4. Handle idle time if no process is ready to run
        if not current_proc:
            next_arrival = procs_to_arrive[0].arrival_time if procs_to_arrive else float('inf')
            next_io_finish = min([p.io_completion_time for p in waiting_queue]) if waiting_queue else float('inf')
            next_event_time = min(next_arrival, next_io_finish)
            if next_event_time == float('inf'): break
            if time < next_event_time:
                gantt_chart.append({'pid': 0, 'state': 'IDLE', 'start': time, 'end': next_event_time})
                time = next_event_time
            continue

        # 5. Execute for one time unit and update wait times
        time += 1
        current_proc.remaining_burst_time -= 1
        if current_proc.priority >= 5: # Only decrement time slice for RR queue
            time_slice -= 1
        
        for proc in high_priority_q: proc.wait_time += 1
        for proc in low_priority_q: proc.wait_time += 1

        # 6. Check if the running process's task is complete (burst finished or quantum expired)
        burst_finished = current_proc.remaining_burst_time <= 0
        quantum_expired = time_slice <= 0

        if burst_finished or quantum_expired:
            gantt_chart[-1]['end'] = time
            if burst_finished:
                current_proc.burst_index += 1
                if current_proc.burst_index >= len(current_proc.bursts):
                    current_proc.turnaround_time = time - current_proc.arrival_time
                    finished_procs.append(current_proc)
                else:
                    io_burst = current_proc.bursts[current_proc.burst_index]
                    current_proc.io_completion_time = time + io_burst
                    waiting_queue.append(current_proc)
                    gantt_chart.append({'pid': current_proc.pid, 'state': 'IO', 'start': time, 'end': current_proc.io_completion_time})
                    current_proc.burst_index += 1
                    if current_proc.burst_index < len(current_proc.bursts):
                        current_proc.remaining_burst_time = current_proc.bursts[current_proc.burst_index]
            else: # Quantum expired
                if current_proc.priority >= 5:
                    high_priority_q.append(current_proc)
                else: # Should not happen for FCFS
                    low_priority_q.append(current_proc)
            current_proc = None
            
    return gantt_chart, finished_procs
