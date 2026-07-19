import threading


INCREMENTS_PER_THREAD = 100_000


def run_unsynchronized_demo():
    counter = 0

    # The barrier makes both threads read the counter
    # before either thread writes the updated value.
    barrier = threading.Barrier(2)

    def worker():
        nonlocal counter

        for _ in range(INCREMENTS_PER_THREAD):
            # Read the current value
            current_value = counter

            # Both threads wait here after reading.
            # This forces them to read the same value.
            barrier.wait()

            # Write the updated value
            counter = current_value + 1

    t1 = threading.Thread(target=worker)
    t2 = threading.Thread(target=worker)

    t1.start()
    t2.start()

    t1.join()
    t2.join()

    expected = INCREMENTS_PER_THREAD * 2

    print("\n--- Unsynchronized Version ---")
    print("Expected final count:", expected)
    print("Actual final count:  ", counter)
    print("Correct:", counter == expected)

    print(
        "The result is incorrect because both threads "
        "read the same value before writing."
    )


def run_synchronized_demo():
    counter = 0

    # Binary semaphore.
    # Only one thread can enter the critical section at a time.
    semaphore = threading.Semaphore(1)

    def worker():
        nonlocal counter

        for _ in range(INCREMENTS_PER_THREAD):
            # Wait
            semaphore.acquire()

            # Critical section
            current_value = counter
            counter = current_value + 1

            # Signal
            semaphore.release()

    t1 = threading.Thread(target=worker)
    t2 = threading.Thread(target=worker)

    t1.start()
    t2.start()

    t1.join()
    t2.join()

    expected = INCREMENTS_PER_THREAD * 2

    print("\n--- Synchronized Version ---")
    print("Expected final count:", expected)
    print("Actual final count:  ", counter)
    print("Correct:", counter == expected)

    print(
        "The result is correct because the semaphore "
        "allows only one thread to update the counter at a time."
    )


if __name__ == "__main__":
    run_unsynchronized_demo()
    run_synchronized_demo()
