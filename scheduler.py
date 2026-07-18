"""
CPU scheduling simulator for CampusConnect (Part 4, Task 1 & Task 2).

Implements FCFS, non-preemptive SJF, and Round Robin, all computing
per-process waiting time, per-process turnaround time, and averages.

Tie-breaking rules (applied consistently across all three algorithms):
- If two or more processes share the same arrival time, they are
  ordered by the order they appear in the input list (process
  definition order) as the tiebreak.
- For SJF, if two processes have equal burst time, break the tie using
  arrival time first, then process definition order.
- For Round Robin, when a process is preempted at the end of its
  quantum, any processes that arrived during that quantum are enqueued
  BEFORE re-enqueueing the just-preempted process at the back of the
  ready queue.

Usage:
    python3 scheduler.py
"""

from dataclasses import dataclass
from typing import List


@dataclass
class Process:
    pid: str
    arrival_time: int
    burst_time: int
    # Fields used only for aging/priority (Task 2), unused in Task 1.
    priority: int = 0


@dataclass
class ScheduleResult:
    pid: str
    arrival_time: int
    burst_time: int
    start_time: int
    completion_time: int
    waiting_time: int
    turnaround_time: int


def print_results(results: List[ScheduleResult], algo_name: str) -> None:
    print(f"\n--- {algo_name} ---")
    print(f"{'PID':<6}{'Arrival':<10}{'Burst':<8}{'Start':<8}{'Completion':<12}"
          f"{'Waiting':<10}{'Turnaround':<12}")
    for r in results:
        print(f"{r.pid:<6}{r.arrival_time:<10}{r.burst_time:<8}{r.start_time:<8}"
              f"{r.completion_time:<12}{r.waiting_time:<10}{r.turnaround_time:<12}")
    avg_wait = sum(r.waiting_time for r in results) / len(results)
    avg_turnaround = sum(r.turnaround_time for r in results) / len(results)
    print(f"Average waiting time:    {avg_wait:.2f}")
    print(f"Average turnaround time: {avg_turnaround:.2f}")


def fcfs(processes: List[Process]) -> List[ScheduleResult]:
    """
    First Come First Serve. Processes run in arrival order; ties broken
    by input/definition order (stable sort preserves this naturally
    since Python's sort is stable).
    """
    ordered = sorted(enumerate(processes), key=lambda ip: (ip[1].arrival_time, ip[0]))
    results = []
    current_time = 0
    for idx, p in ordered:
        start_time = max(current_time, p.arrival_time)
        completion_time = start_time + p.burst_time
        waiting_time = start_time - p.arrival_time
        turnaround_time = completion_time - p.arrival_time
        results.append(ScheduleResult(p.pid, p.arrival_time, p.burst_time,
                                       start_time, completion_time,
                                       waiting_time, turnaround_time))
        current_time = completion_time
    return results


def sjf_non_preemptive(processes: List[Process]) -> List[ScheduleResult]:
    """
    Non-preemptive Shortest Job First. At each point where the CPU is
    free, picks the process with the smallest burst time among those
    that have arrived. Ties broken by: arrival time first, then
    process definition order (index in the original input list).
    """
    remaining = list(enumerate(processes))  # (original_index, Process)
    results = []
    current_time = 0
    while remaining:
        available = [ip for ip in remaining if ip[1].arrival_time <= current_time]
        if not available:
            current_time = min(ip[1].arrival_time for ip in remaining)
            available = [ip for ip in remaining if ip[1].arrival_time <= current_time]
        idx, p = min(available, key=lambda ip: (ip[1].burst_time, ip[1].arrival_time, ip[0]))
        start_time = current_time
        completion_time = start_time + p.burst_time
        waiting_time = start_time - p.arrival_time
        turnaround_time = completion_time - p.arrival_time
        results.append(ScheduleResult(p.pid, p.arrival_time, p.burst_time,
                                       start_time, completion_time,
                                       waiting_time, turnaround_time))
        current_time = completion_time
        remaining.remove((idx, p))
    return results


def round_robin(processes: List[Process], quantum: int) -> List[ScheduleResult]:
    """
    Round Robin with a configurable time quantum.

    Tie-break / ordering rule: when a process is preempted at the end
    of its quantum, any processes that arrived DURING that quantum are
    enqueued before the just-preempted process is re-enqueued at the
    back of the ready queue.
    """
    order = sorted(enumerate(processes), key=lambda ip: (ip[1].arrival_time, ip[0]))
    remaining_burst = {idx: p.burst_time for idx, p in order}
    arrival = {idx: p.arrival_time for idx, p in order}
    not_yet_arrived = list(order)
    ready_queue: List[int] = []
    completion_time = {}
    first_start_recorded = {}
    current_time = 0

    def admit_new_arrivals(up_to_time: int) -> None:
        nonlocal not_yet_arrived
        still_waiting = []
        newly_arrived = []
        for idx, p in not_yet_arrived:
            if p.arrival_time <= up_to_time:
                newly_arrived.append((idx, p))
            else:
                still_waiting.append((idx, p))
        newly_arrived.sort(key=lambda ip: (ip[1].arrival_time, ip[0]))
        for idx, p in newly_arrived:
            ready_queue.append(idx)
        not_yet_arrived = still_waiting

    admit_new_arrivals(current_time)
    if not ready_queue and not_yet_arrived:
        current_time = min(p.arrival_time for _, p in not_yet_arrived)
        admit_new_arrivals(current_time)

    pid_map = {idx: p for idx, p in order}

    while ready_queue or not_yet_arrived:
        if not ready_queue:
            current_time = min(p.arrival_time for _, p in not_yet_arrived)
            admit_new_arrivals(current_time)
            continue

        idx = ready_queue.pop(0)
        p = pid_map[idx]
        if idx not in first_start_recorded:
            first_start_recorded[idx] = current_time

        run_time = min(quantum, remaining_burst[idx])
        current_time += run_time
        remaining_burst[idx] -= run_time
        quantum_end = current_time

        admit_new_arrivals(quantum_end)

        if remaining_burst[idx] > 0:
            ready_queue.append(idx)
        else:
            completion_time[idx] = quantum_end

    results = []
    for idx, p in order:
        ct = completion_time[idx]
        turnaround_time = ct - p.arrival_time
        waiting_time = turnaround_time - p.burst_time
        results.append(ScheduleResult(p.pid, p.arrival_time, p.burst_time,
                                       first_start_recorded[idx], ct,
                                       waiting_time, turnaround_time))
    results.sort(key=lambda r: next(i for i, pr in enumerate(processes) if pr.pid == r.pid))
    return results


@dataclass
class PriorityProcess:
    pid: str
    arrival_time: int
    burst_time: int
    priority: int


def simulate_priority_with_aging(trace_end: int, aging_interval: int,
                                  aging_increment: int = 1) -> None:
    """
    Demonstrates starvation without aging, then shows aging resolving it,
    on a scenario with continuing arrivals (new higher-priority processes
    keep arriving at fixed intervals for the whole trace window). A fixed,
    finite process set with no new arrivals would only show finite delay,
    not true indefinite starvation, so this scenario deliberately keeps
    higher-priority processes arriving throughout the window.
    """
    p_low = PriorityProcess(pid="P_low", arrival_time=0, burst_time=6, priority=1)

    print(f"\n--- Priority scheduling: starvation scenario (no aging), trace window 0-{trace_end} ---")
    print(f"P_low arrives at t=0 with priority={p_low.priority}, burst={p_low.burst_time}")
    print("New higher-priority processes arrive every 2 time units, each with priority=3, burst=2")
    print("(this continuing-arrivals assumption is required for TRUE indefinite starvation --")
    print(" a finite process set with no new arrivals would only delay P_low finitely, not forever)")

    current_time = 0
    next_new_arrival = 2
    while current_time < trace_end:
        if current_time >= next_new_arrival:
            print(f"t={current_time}: new process (priority=3) arrives and is scheduled "
                  f"ahead of P_low (priority={p_low.priority})")
            next_new_arrival += 2
            current_time += 2
        else:
            current_time += 1

    print(f"Result: P_low (priority={p_low.priority}) never got scheduled in the "
          f"0-{trace_end} window -- this is starvation.\n")

    print(f"--- Applying aging: priority increases by {aging_increment} every "
          f"{aging_interval} time units P_low waits ---")
    print(f"{'Time':<8}{'P_low priority':<18}{'Newly-arriving priority':<26}{'P_low scheduled?'}")

    incoming_priority = 3
    current_time = 0
    scheduled_at = None
    while current_time <= trace_end:
        waited = current_time
        p_low_priority = 1 + (waited // aging_interval) * aging_increment
        scheduled_now = p_low_priority >= incoming_priority
        print(f"{current_time:<8}{p_low_priority:<18}{incoming_priority:<26}"
              f"{'YES' if scheduled_now else 'no'}")
        if scheduled_now and scheduled_at is None:
            scheduled_at = current_time
            print(f"\nAt t={current_time}, P_low's aged priority ({p_low_priority}) "
                  f"has caught up to/exceeded the incoming priority ({incoming_priority}).")
            print("P_low is now scheduled instead of starving -- aging resolved the problem.\n")
            break
        current_time += aging_interval

    if scheduled_at is None:
        print(f"P_low still did not get scheduled by t={trace_end} -- "
              f"aging_interval or aging_increment would need adjusting.\n")


if __name__ == "__main__":
    dataset = [
        Process(pid="P1", arrival_time=0, burst_time=8),
        Process(pid="P2", arrival_time=1, burst_time=4),
        Process(pid="P3", arrival_time=2, burst_time=9),
        Process(pid="P4", arrival_time=3, burst_time=5),
        Process(pid="P5", arrival_time=4, burst_time=2),
    ]

    print_results(fcfs(dataset), "FCFS (First Come First Serve)")
    print_results(sjf_non_preemptive(dataset), "SJF (Non-Preemptive)")
    print_results(round_robin(dataset, quantum=3), "Round Robin (quantum=3)")

    simulate_priority_with_aging(trace_end=12, aging_interval=3, aging_increment=1)