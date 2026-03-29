#!/usr/bin/env python3
"""job_sched: Priority job scheduler with dependencies."""
import heapq, sys, time

class Job:
    def __init__(self, name, fn, priority=0, deps=None):
        self.name = name
        self.fn = fn
        self.priority = priority
        self.deps = set(deps or [])
        self.result = None
        self.status = "pending"

    def __lt__(self, other):
        return self.priority < other.priority

class Scheduler:
    def __init__(self):
        self.jobs = {}
        self.completed = set()

    def add(self, name, fn, priority=0, deps=None):
        job = Job(name, fn, priority, deps)
        self.jobs[name] = job
        return job

    def _ready(self):
        ready = []
        for job in self.jobs.values():
            if job.status == "pending" and job.deps.issubset(self.completed):
                heapq.heappush(ready, job)
        return ready

    def run(self):
        results = {}
        while True:
            ready = self._ready()
            if not ready:
                pending = [j for j in self.jobs.values() if j.status == "pending"]
                if pending:
                    raise RuntimeError(f"Deadlock: {[j.name for j in pending]}")
                break
            while ready:
                job = heapq.heappop(ready)
                try:
                    job.result = job.fn(results)
                    job.status = "done"
                    results[job.name] = job.result
                except Exception as e:
                    job.status = "failed"
                    results[job.name] = e
                self.completed.add(job.name)
        return results

def test():
    s = Scheduler()
    order = []
    s.add("a", lambda r: order.append("a") or "A", priority=0)
    s.add("b", lambda r: order.append("b") or "B", priority=1, deps=["a"])
    s.add("c", lambda r: order.append("c") or f"C({r['a']},{r['b']})", priority=0, deps=["a", "b"])
    results = s.run()
    assert order.index("a") < order.index("b")
    assert order.index("b") < order.index("c")
    assert results["c"] == "C(A,B)"
    # Deadlock detection
    s2 = Scheduler()
    s2.add("x", lambda r: 1, deps=["y"])
    s2.add("y", lambda r: 2, deps=["x"])
    try:
        s2.run()
        assert False
    except RuntimeError as e:
        assert "Deadlock" in str(e)
    # Priority ordering
    s3 = Scheduler()
    order2 = []
    s3.add("low", lambda r: order2.append("low"), priority=10)
    s3.add("high", lambda r: order2.append("high"), priority=1)
    s3.add("mid", lambda r: order2.append("mid"), priority=5)
    s3.run()
    assert order2 == ["high", "mid", "low"]
    print("All tests passed!")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "test": test()
    else: print("Usage: job_sched.py test")
