# CampusConnect - Part 4: CPU Scheduling Simulation, Synchronization & Deadlock Analysis

**Language used:** Python 3

## Task 4: Deadlock analysis

### Scenario

CampusConnect's backend has three concurrent processes handling
different parts of a student's request during peak enrollment: P1
(the enrollment-processing process), P2 (the notification process),
and P3 (the report-generation process). They contend over three
resources: R1 (a database connection), R2 (a file lock, used for
writing to a log file), and R3 (a cache lock, used to update the
cached course-seat-count).

The situation plays out like this:

- P1 holds R1 (database connection) and is requesting R2 (file lock),
  because it needs to log the enrollment before releasing the DB
  connection.
- P2 holds R2 (file lock) and is requesting R3 (cache lock), because
  it needs to update the cache before it can finish writing the log
  entry.
- P3 holds R3 (cache lock) and is requesting R1 (database connection),
  because it needs to re-read enrollment data from the database before
  releasing the cache lock.

None of the three processes can proceed, because each is waiting on a
resource held by another, in a cycle.

### The four necessary conditions

1. **Mutual exclusion:** each of R1, R2, and R3 can only be held by
   one process at a time (a DB connection, file lock, and cache lock
   are all exclusive-access resources by nature) - so no two processes
   can hold the same resource simultaneously.

2. **Hold-and-wait:** each process is holding onto a resource it
   already has while waiting for another - e.g., P1 holds R1 while
   waiting for R2, instead of releasing R1 first.

3. **No preemption:** none of R1, R2, or R3 can be forcibly taken away
   from the process holding it - P1 cannot be forced to give up R1 just
   because P3 needs it; P3 has to wait until P1 releases it
   voluntarily.

4. **Circular wait:** there's a closed chain of waiting - P1 waits on
   P2 (via R2), P2 waits on P3 (via R3), and P3 waits on P1 (via R1),
   forming a cycle with no process able to break out of it on its own.

### Resource allocation graph (as text)

\`\`\`
R1 -> P1 (allocated)
P1 -> R2 (requested)
R2 -> P2 (allocated)
P2 -> R3 (requested)
R3 -> P3 (allocated)
P3 -> R1 (requested)
\`\`\`

### Which single edge, if removed, breaks the circular wait

If **P3 -> R1 (requested)** is removed - meaning P3 no longer needs to
request the database connection R1 (say, if it could work with a
cached copy of the enrollment data instead of re-reading from the DB)
- the cycle is broken. P1 would still be waiting on R2, and P2 would
still be waiting on R3, but P3 would no longer be waiting on anything,
so it could finish and release R3, which lets P2 proceed, which
releases R2, which lets P1 proceed. The circular chain collapses once
any single edge in the cycle is removed, and this one is the most
natural to remove since P3's need for R1 was the "optional" part of
its logic in the first place (re-confirming data it could have
gotten from cache).

### Deadlock prevention strategy

**Impose resource ordering.** If we assign a fixed global order to the
resources - say R1, then R2, then R3 - and require every process to
request resources only in that increasing order, this scenario
couldn't happen. P3 would never be allowed to hold R3 and then request
R1, since R1 comes before R3 in the ordering; it would have to request
R1 first if it needed both.

**One limitation:** this requires every process in the system to know
and follow the same global resource ordering ahead of time, which can
be hard to enforce as CampusConnect's backend grows and more
independent teams/services start adding new processes that touch
shared resources - a new process added later might not follow the
convention if it isn't well documented and enforced, silently
reintroducing the possibility of deadlock.
