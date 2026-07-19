## Task 4: Deadlock Analysis

### Scenario

CampusConnect's backend has three processes working during peak enrollment:

* **P1:** Enrollment-processing process
* **P2:** Notification process
* **P3:** Report-generation process

These processes share three resources:

* **R1:** Database connection
* **R2:** File lock used for writing to a log file
* **R3:** Cache lock used to update the cached course seat count

The deadlock happens in the following way:

* **P1 holds R1** and requests **R2** because it needs to log the enrollment before releasing the database connection.
* **P2 holds R2** and requests **R3** because it needs to update the cache before finishing the log operation.
* **P3 holds R3** and requests **R1** because it needs to read the latest enrollment data from the database before releasing the cache lock.

At this point, none of the processes can continue because every process is waiting for a resource held by another process.

### The Four Necessary Conditions for Deadlock

#### 1. Mutual Exclusion

Each resource can only be held by one process at a time. The database connection, file lock, and cache lock are exclusive resources, so two processes cannot use the same resource simultaneously.

#### 2. Hold and Wait

Each process is holding one resource while waiting for another resource. For example, P1 is holding R1 while waiting for R2.

#### 3. No Preemption

A resource cannot be forcibly taken away from the process currently holding it. For example, P3 cannot simply take R1 from P1. P1 must release R1 itself.

#### 4. Circular Wait

The processes form a circular waiting chain:

* P1 is waiting for R2, which is held by P2.
* P2 is waiting for R3, which is held by P3.
* P3 is waiting for R1, which is held by P1.

This creates a cycle, so the processes remain blocked.

### Resource Allocation Graph

```text
R1 -> P1 (allocated)
P1 -> R2 (requested)

R2 -> P2 (allocated)
P2 -> R3 (requested)

R3 -> P3 (allocated)
P3 -> R1 (requested)
```

The circular dependency is:

```text
P1 -> R2 -> P2 -> R3 -> P3 -> R1 -> P1
```

### Breaking the Circular Wait

The edge **P3 -> R1 (requested)** can be removed.

This means P3 would no longer request the database connection. For example, P3 could use the cached enrollment data instead of reading the database again.

Once P3 no longer waits for R1, the circular wait is broken. P3 can finish and release R3. P2 can then continue and release R2, allowing P1 to continue as well.

Therefore, removing this single request prevents the deadlock in this scenario.

### Deadlock Prevention Strategy

I would use **resource ordering**.

A fixed order can be assigned to the resources:

```text
R1 < R2 < R3
```

Every process must request resources in this order.

For example, a process cannot hold R3 and then request R1. If it needs both resources, it must request R1 first.

This prevents circular wait because all processes follow the same resource order.

### Limitation

The main limitation is that every process and service must follow the same ordering rule.

As CampusConnect grows, more services may be added by different teams. A new service that does not follow the global resource order could reintroduce the possibility of deadlock. Therefore, the ordering rule needs to be properly documented and enforced.

