"""Fix 1 (3DT-2048, 3DT-2585): unusable input is rejected with one sentence, nothing written."""
import os
import struct

import pytest

from conftest import run_tool


def _patch(path, pos, data):
    with open(path, "r+b") as f:
        f.seek(pos)
        f.write(data)


def _assert_rejected(inp, out, capsys, words):
    rc = run_tool(inp, out)
    err = capsys.readouterr().err
    assert rc == 1
    assert os.listdir(out) == []
    msg = [l for l in err.splitlines() if l.startswith("Error:")][0]
    assert all(w in msg for w in words), msg
    assert msg.count(". ") == 0  # one sentence


def test_not_las(tmp_path, capsys):
    p = tmp_path / "x.las"
    p.write_bytes(b"hello world" * 50)
    _assert_rejected(p, tmp_path / "o", capsys, ["not a LAS/LAZ"])


def test_version_15(mk, tmp_path, capsys):
    p = mk()
    _patch(p, 24, b"\x01\x05")
    _assert_rejected(p, tmp_path / "o", capsys, ["1.5", "not supported"])


def test_zero_points(mk, tmp_path, capsys):
    p = mk(n=1)
    _patch(p, 107, struct.pack("<I", 0))
    _assert_rejected(p, tmp_path / "o", capsys, ["no points"])


def test_truncated(mk, tmp_path, capsys):
    p = mk(n=5000)
    os.truncate(p, os.path.getsize(p) // 2)
    _assert_rejected(p, tmp_path / "o", capsys, ["truncated"])


@pytest.mark.parametrize("pos,val,word", [(131, 0.0, "X scale"), (139, float("nan"), "Y scale"),
                                          (147, -0.01, "Z scale"), (155, float("inf"), "X offset")])
def test_bad_scale_offset(mk, tmp_path, capsys, pos, val, word):
    p = mk()
    _patch(p, pos, struct.pack("<d", val))
    _assert_rejected(p, tmp_path / "o", capsys, [word])


@pytest.mark.parametrize("scale", [0.002, 0.0003, 1e-8])
def test_odd_scales_are_read(mk, tmp_path, scale):
    if scale == 1e-8:
        p = mk(x0=7.85, y0=47.99, extent=0.0002, scale=(1e-8, 1e-8, 0.001), offset=(7.0, 47.0, 0.0), epsg=None)
    else:
        p = mk(scale=(scale, scale, scale))
    out = tmp_path / "o"
    # Degree values without a CRS stop and ask since H4, so the 1e-8 case names its CRS.
    extra = ("--source-crs", "4326") if scale == 1e-8 else ()
    assert run_tool(p, out, *extra) == 0
    assert any(f.endswith(".laz") for f in os.listdir(out))
