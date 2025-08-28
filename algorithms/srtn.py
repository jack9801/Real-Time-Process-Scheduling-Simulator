# algorithms/srtn.py

def schedule_srtn(processes):
    """Corrected Preemptive Shortest Remaining Time Next algorithm."""
    time = 0.0
    ready_queue = []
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
        
        newly_ready = [p for p in waiting_queue if p.io_completion_time <= time]
        if newly_ready:
            newly_ready.sort(key=lambda p: p.io_completion_time)
            for proc in newly_ready:
                proc.last_ready_time = time
                waiting_queue.remove(proc)
                ready_queue.append(proc)

        # Preemption Check
        if ready_queue:
            ready_queue.sort(key=lambda p: p.remaining_burst_time)
            shortest_in_ready = ready_queue[0]
            if current_proc and shortest_in_ready.remaining_burst_time < current_proc.remaining_burst_time:
                # Preempt
                if gantt_chart and gantt_chart[-1]['pid'] == current_proc.pid:
                    gantt_chart[-1]['end'] = time
                current_proc.last_ready_time = time
                ready_queue.append(current_proc)
                current_proc = None

        # Dispatch a new process if CPU is idle
        if not current_proc and ready_queue:
            ready_queue.sort(key=lambda p: p.remaining_burst_time)
            current_proc = ready_queue.pop(0)
            current_proc.wait_time += (time - current_proc.last_ready_time)
            gantt_chart.append({'pid': current_proc.pid, 'state': 'CPU', 'start': time, 'end': -1})

        # If still no process, advance time to the next event
        if not current_proc:
            next_arrival = procs_to_arrive[0].arrival_time if procs_to_arrive else float('inf')
            next_io_finish = min([p.io_completion_time for p in waiting_queue]) if waiting_queue else float('inf')
            next_event_time = min(next_arrival, next_io_finish)
            if next_event_time == float('inf'): break
            if time < next_event_time:
                gantt_chart.append({'pid': 0, 'state': 'IDLE', 'start': time, 'end': next_event_time})
                time = next_event_time
            continue

        # Execute for one time unit
        time += 1
        current_proc.remaining_burst_time -= 1

        # Check if the running process finished its burst
        if current_proc.remaining_burst_time <= 0:
            if gantt_chart and gantt_chart[-1]['pid'] == current_proc.pid:
                gantt_chart[-1]['end'] = time
            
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
            current_proc = None
            
    return gantt_chart, finished_procs
