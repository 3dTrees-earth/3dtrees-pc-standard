"""The Galaxy wrapper writes the output under the input's name (./input.laz), and the input may be a
symlink to a read-only dataset: the input must stay intact and the output must replace the link."""
import os
import stat

import laspy
import numpy as np

from conftest import make_las, run_tool


def test_output_with_the_input_name_via_symlink(tmp_path):
    src = make_las(tmp_path / "dataset.las", pf=1, n=3000)
    before = open(src, "rb").read()
    os.chmod(src, stat.S_IRUSR | stat.S_IRGRP)  # read-only like a Galaxy dataset
    work = tmp_path / "job"
    work.mkdir()
    os.symlink(src, work / "input.laz")
    assert run_tool(work / "input.laz", work) == 0
    assert open(src, "rb").read() == before
    assert not os.path.islink(work / "input.laz")
    out = laspy.read(work / "input.laz")
    assert np.array_equal(np.asarray(out.points.array["X"]), np.asarray(laspy.read(src).points.array["X"]))
    assert not [f for f in os.listdir(work) if f.endswith(".tmp")]


def test_output_with_the_input_name_copied(tmp_path):
    work = tmp_path / "job"
    work.mkdir()
    src = make_las(work / "input.laz", pf=1, n=3000)
    x = np.asarray(laspy.read(src).points.array["X"]).copy()
    assert run_tool(src, work) == 0
    assert np.array_equal(np.asarray(laspy.read(work / "input.laz").points.array["X"]), x)
