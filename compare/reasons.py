"""Reasons for changed outputs between the faithful 1.2.1 port and 1.3.0.

(case regex, "<file> <key>" regex, reason). First match wins; anything unmatched is a bug.
"""
REASONS = [
    # fix 1: rejects and odd scales
    (r"^s_reject_", r"exit status|\(file\)", "fix 1 (3DT-2048/2585): unusable input rejected, nothing written"),
    (r"^s_(scale_0002|scale_0003_nondecimal|dji_degrees_1e-8)$", r".", "fix 1: odd but valid scale factors are read (1.2.1 stopped)"),
]
