"""JSON-lines logging in the shape of ``logger::layout_json()`` (logger 0.4.1)."""
from __future__ import annotations

import json
import os
import platform
import sys
import time


class RLogger:
    def __init__(self):
        self.path: str | None = None
        u = platform.uname()
        self.base = {
            "ns": "global", "ans": "global", "topenv": "R_GlobalEnv", "fn": "eval",
            "node": u.node, "arch": u.machine, "os_name": u.system, "os_release": u.release,
            "os_version": u.version, "pid": os.getpid(), "user": "unknown",
        }

    def to_file(self, path: str) -> None:
        self.path = path

    def _emit(self, level: str, msg: str) -> None:
        rec = {"time": time.strftime("%Y-%m-%d %H:%M:%S"), "level": level}
        rec.update(self.base)
        rec["msg"] = msg
        line = json.dumps(rec, ensure_ascii=False, separators=(",", ":"))
        if self.path is None:
            sys.stderr.write(line + "\n")
        else:
            with open(self.path, "a", encoding="utf-8") as f:
                f.write(line + "\n")

    def info(self, msg: str) -> None:
        self._emit("INFO", msg)

    def warn(self, msg: str) -> None:
        self._emit("WARN", msg)

    def error(self, msg: str) -> None:
        self._emit("ERROR", msg)


def r_num(x: float) -> str:
    """How glue/as.character prints a double (15 significant digits)."""
    if x != x:
        return "NaN"
    if x in (float("inf"), float("-inf")):
        return "Inf" if x > 0 else "-Inf"
    s = "%.15g" % x
    if "e" in s:
        m, e = s.split("e")
        ei = int(e)
        s = f"{m}e{'+' if ei >= 0 else '-'}{abs(ei):02d}"
    return s
