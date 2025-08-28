# algorithms/rr.py
from collections import deque

def schedule_rr(processes, quantum):
    time = 0.0
    ready_queue = deque()
    waiting_queue = []
    finished_procs = []
    gantt_chart = []
    procs_to_arrive = sorted(processes, key=lambda p: p.arrival_time)
    current_proc = None

    while procs_to_arrive or ready_queue or waiting_queue or current_proc:
        # Add newly arrived and I/O-finished processes
        while procs_to_arrive and procs_to_arrive[0].arrival_time <= time:
            proc = procs_to_arrive.pop(0)
            proc.last_ready_time = time
            ready_queue.append(proc)
        
        newly_ready = sorted([p for p in waiting_queue if p.io_completion_time <= time], key=lambda p: p.io_completion_time)
        for proc in newly_ready:
            proc.last_ready_time = time
            waiting_queue.remove(proc)
            ready_queue.append(proc)

        # If a process was running, its slice is now over.
        if current_proc:
            if current_proc.remaining_burst_time > 0:
                current_proc.last_ready_time = time
                ready_queue.append(current_proc)
            else:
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
            current_proc = None

        # Dispatch if CPU is idle
        if not current_proc and ready_queue:
            current_proc = ready_queue.popleft()
            current_proc.wait_time += (time - current_proc.last_ready_time)
            
            start_time = time
            exec_time = min(current_proc.remaining_burst_time, quantum)
            time += exec_time
            gantt_chart.append({'pid': current_proc.pid, 'state': 'CPU', 'start': start_time, 'end': time})
            current_proc.remaining_burst_time -= exec_time
        
        # Handle idle time
        else:
            if not ready_queue and not current_proc:
                next_arrival = procs_to_arrive[0].arrival_time if procs_to_arrive else float('inf')
                next_io_finish = min([p.io_completion_time for p in waiting_queue]) if waiting_queue else float('inf')
                next_event_time = min(next_arrival, next_io_finish)
                if next_event_time == float('inf'): break
                if time < next_event_time:
                    gantt_chart.append({'pid': 0, 'state': 'IDLE', 'start': time, 'end': next_event_time})
                    time = next_event_time
                continue
            
    return gantt_chart, finished_procs
