# algorithms/fcfs.py
from collections import deque

def schedule_fcfs(processes):
    """
    Corrected First-Come, First-Served algorithm.
    Uses a proper queue and event-driven time progression.
    """
    time = 0.0
    ready_queue = deque()
    waiting_queue = []
    finished_procs = []
    gantt_chart = []
    
    procs_to_arrive = sorted(processes, key=lambda p: p.arrival_time)

    while procs_to_arrive or ready_queue or waiting_queue:
        # Move newly arrived and I/O-finished processes to the ready queue
        while procs_to_arrive and procs_to_arrive[0].arrival_time <= time:
            proc = procs_to_arrive.pop(0)
            proc.state = "Ready"
            proc.last_ready_time = time
            ready_queue.append(proc)
        
        newly_ready = [p for p in waiting_queue if p.io_completion_time <= time]
        if newly_ready:
            newly_ready.sort(key=lambda p: p.io_completion_time)
            for proc in newly_ready:
                proc.state = "Ready"
                proc.last_ready_time = time
                waiting_queue.remove(proc)
                ready_queue.append(proc)

        if not ready_queue:
            # If nothing is ready, advance time to the next event
            next_arrival = procs_to_arrive[0].arrival_time if procs_to_arrive else float('inf')
            next_io_finish = min([p.io_completion_time for p in waiting_queue]) if waiting_queue else float('inf')
            next_event_time = min(next_arrival, next_io_finish)
            
            if next_event_time == float('inf'): break # No more events
            
            if time < next_event_time:
                gantt_chart.append({'pid': 0, 'state': 'IDLE', 'start': time, 'end': next_event_time})
                time = next_event_time
            continue

        # FCFS uses a FIFO queue
        current_proc = ready_queue.popleft()
        
        # Calculate wait time for this interval
        current_proc.wait_time += (time - current_proc.last_ready_time)
        
        start_time = time
        burst_duration = current_proc.remaining_burst_time
        time += burst_duration
        gantt_chart.append({'pid': current_proc.pid, 'state': 'CPU', 'start': start_time, 'end': time})
        
        current_proc.burst_index += 1
        if current_proc.burst_index >= len(current_proc.bursts):
            current_proc.state = "Terminated"
            current_proc.turnaround_time = time - current_proc.arrival_time
            finished_procs.append(current_proc)
        else:
            current_proc.state = "Waiting"
            io_burst = current_proc.bursts[current_proc.burst_index]
            current_proc.io_completion_time = time + io_burst
            waiting_queue.append(current_proc)
            gantt_chart.append({'pid': current_proc.pid, 'state': 'IO', 'start': time, 'end': current_proc.io_completion_time})
            current_proc.burst_index += 1
            if current_proc.burst_index < len(current_proc.bursts):
                current_proc.remaining_burst_time = current_proc.bursts[current_proc.burst_index]

    return gantt_chart, finished_procs
