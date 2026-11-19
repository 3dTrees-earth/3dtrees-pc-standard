"""CRS record cases from production uploads (3DT-3011): what 1.3.0 writes for each.

Cases are built by tests/crs_cases.py. Every output must be LAS 1.4 with exactly one WKT record and no
GeoKeys, at the original coordinates. xfail marks known gaps that are not fixed yet; each one names
the result 1.3.0 should give.
"""
import glob
import json
import os
import sys

import laspy
import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from conftest import run_tool  # noqa: E402
from crs_cases import CASES, X0, Y0, build  # noqa: E402

# case: (horizontal EPSG, vertical EPSG or None)
EXPECTED = {
    "A": (25832, 7837), "B": (25832, 7837), "C": (25832, None), "D": (25832, None), "E": (25832, None),
    "F1": (25832, 7837), "F2": (25832, 7837), "F3": (25832, 7837), "F4": (25832, 7837),
    "G1": (25832, 7837), "G2": (25832, 7837), "G3": (25832, 7837),
    "H1": (25832, 7837), "H2": (25832, 7837),
    "I1": (32632, None), "I2": (32632, None), "I3": (32632, None),
}


def _run(case, tmp_path):
    inp = build(case, tmp_path / f"{case}.las", n=2000)
    out = tmp_path / "o"
    assert run_tool(inp, out) == 0
    laz = glob.glob(str(out / "*.la[sz]"))
    assert len(laz) == 1
    meta = json.load(open(glob.glob(str(out / f"{case}.json"))[0]))
    return laz[0], meta


def _crs_records(path):
    with laspy.open(path) as r:
        h = r.header
        vlrs = list(h.vlrs) + list(h.evlrs or [])
        return h, [v for v in vlrs if v.record_id == 2112], [v for v in vlrs if v.record_id in (34735, 34736, 34737)]


def _epsgs(crs):
    if crs.is_compound:
        return tuple(s.to_epsg(min_confidence=70) for s in crs.sub_crs_list)
    return crs.to_epsg(min_confidence=70), None


@pytest.mark.parametrize("case", sorted(EXPECTED))
def test_case_output_crs(case, tmp_path):
    laz, meta = _run(case, tmp_path)
    h, wkts, keys = _crs_records(laz)
    assert (h.version.major, h.version.minor) == (1, 4)
    assert h.global_encoding.wkt
    assert len(wkts) == 1 and not keys
    crs = h.parse_crs()
    hz, vt = EXPECTED[case]
    got = _epsgs(crs.source_crs if crs.is_bound else crs)
    if crs.is_compound:  # sub-CRSs may be bound (TOWGS84, geoid grid); compare their source CRSs
        got = tuple((s.source_crs if s.is_bound else s).to_epsg(min_confidence=70) for s in crs.sub_crs_list)
    assert got == (hz, vt)
    assert meta["crs"]["epsg"] == hz
    assert meta["conversion"] in (None, {})
    assert abs(h.mins[0] - X0) < 60 and abs(h.mins[1] - Y0) < 60  # never shifted


def test_wkt_bit_unset_is_recorded(tmp_path):  # F1 = 4697/4698 header: WKT VLR, global encoding 1
    _, meta = _run("F1", tmp_path)
    assert any("WKT bit is not set" in r for r in meta["repairs"])


def test_syssifoss_3axis_wkt_is_identified(tmp_path):  # E: 3-axis PROJCS, no GeoKeys
    _, meta = _run("E", tmp_path)
    assert any("Identified the CRS as EPSG:25832" in r for r in meta["repairs"])


@pytest.mark.xfail(strict=True, reason="gap: the vertical GeoKey 4096=7837 is dropped, output is 25832 only")
def test_f5_geokeys_keep_vertical_crs(tmp_path):
    laz, _ = _run("F5", tmp_path)
    crs = _crs_records(laz)[0].parse_crs()
    assert crs.is_compound and _epsgs(crs) == (25832, 7837)


@pytest.mark.parametrize("case", ["H1", "H2", "I3"])
@pytest.mark.xfail(strict=True, reason="gap: GeoKeys that disagree with the WKT are dropped without a note")
def test_conflicting_geokeys_are_reported(case, tmp_path):
    _, meta = _run(case, tmp_path)
    assert any("GeoKey" in r and "Dropped the VLR" not in r for r in meta["repairs"])


def test_r0_wkt_bit_without_record_uses_geokeys(tmp_path):  # 4597 upload
    laz, meta = _run("R0", tmp_path)
    assert meta["crs"]["epsg"] == 32616 and meta["crs"]["source"] == "file_geokeys"
    assert any("WKT bit is set but the WKT record" in r for r in meta["repairs"])
    h = _crs_records(laz)[0]
    assert h.parse_crs().to_epsg() == 32616 and abs(h.mins[0] - 553700) < 60


def test_r1_shifted_points_with_4978_wkt_are_local(tmp_path):  # 4597 as written by 1.2.1
    laz, meta = _run("R1", tmp_path)
    assert meta["crs"]["source"] == "local" and meta["crs"]["epsg"] is None
    assert any("not usable" in r for r in meta["repairs"])
    h, wkts, keys = _crs_records(laz)
    assert len(wkts) == 1 and not keys and h.parse_crs().is_engineering
    assert h.mins[0] < 60 and h.mins[1] < 60  # 1.3.0 never shifts, so the 1.2.1 shift stays


@pytest.mark.xfail(strict=True, reason="gap: 0..60 m in UTM 16N lies on Isabela (Galapagos), so the land and "
                                       "area-of-use checks pass; points at the false origin are not georeferenced")
def test_r2_shifted_points_with_kept_geokeys_are_local(tmp_path):
    _, meta = _run("R2", tmp_path)
    assert meta["crs"]["source"] == "local"


def test_every_case_is_covered():
    assert set(CASES) == set(EXPECTED) | {"F5", "R0", "R1", "R2"}
