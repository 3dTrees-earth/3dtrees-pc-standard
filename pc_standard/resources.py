"""CPU and memory budget from Galaxy (GALAXY_SLOTS, GALAXY_MEMORY_MB)."""
from __future__ import annotations

import os
from dataclasses import dataclass


def _cgroup_cpus() -> int | None:
    try:
        with open("/sys/fs/cgroup/cpu.max") as f:
            q, p = f.read().split()
        if q != "max":
            return max(1, int(int(q) // int(p)))
    except (OSError, ValueError):
        pass
    try:
        return len(os.sched_getaffinity(0))
    except AttributeError:  # pragma: no cover
        return None


def _cgroup_mem_mb() -> int | None:
    for p in ("/sys/fs/cgroup/memory.max", "/sys/fs/cgroup/memory/memory.limit_in_bytes"):
        try:
            v = open(p).read().strip()
            if v != "max" and int(v) < (1 << 60):
                return int(v) // (1024 * 1024)
        except (OSError, ValueError):
            continue
    return None


@dataclass
class Resources:
    cores: int
    memory_mb: int

    @classmethod
    def from_env(cls) -> "Resources":
        slots = os.environ.get("GALAXY_SLOTS")
        cores = int(slots) if slots and slots.isdigit() and int(slots) > 0 else (_cgroup_cpus() or 1)
        mem = os.environ.get("GALAXY_MEMORY_MB")
        memory_mb = int(mem) if mem and mem.isdigit() and int(mem) > 0 else (_cgroup_mem_mb() or 8192)
        return cls(cores, memory_mb)

    def apply_threads(self) -> None:
        """Must run before lazrs/numpy start their thread pools."""
        os.environ["RAYON_NUM_THREADS"] = str(self.cores)
        for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
            os.environ.setdefault(v, "1")

    def chunk_points(self, record_length: int) -> int:
        """Points per streamed chunk: ~1/8 of the memory grant, in [250k, 8M].

        A chunk costs about (record_length x 3 + 25 columns x 8 bytes x 3) bytes
        per point (raw, encoded and decoded columns with temporaries); at most
        about four chunks are alive at once (prefetch queue, current chunk,
        parallel encoding), so the peak stays near half of the grant.
        """
        per_point = record_length * 3 + 25 * 8 * 3
        budget = self.memory_mb * 1024 * 1024 // 8
        n = budget // per_point
        return int(min(8_000_000, max(250_000, n)))
