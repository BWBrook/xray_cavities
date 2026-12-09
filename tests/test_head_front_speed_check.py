import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts/science"))
from check_head_front_speeds import KPC_MYR, motion


def test_speed_uses_snapshot_times_and_requires_a_contiguous_track():
    times = [1.1, 2.0, 3.2, 4.05, 5.0]
    track = {i: dict(age_myr=t, position=20 + 2.5 * t, domain_contact=False) for i, t in enumerate(times, 1)}
    assert motion(track, 3, "position", 2) == pytest.approx(2.5 * KPC_MYR)
    track[5]["domain_contact"] = True
    assert motion(track, 3, "position", 2) is None
    assert motion(track, 3, "position", 1) == pytest.approx(2.5 * KPC_MYR)
    track[2]["position"] = None
    assert motion(track, 3, "position", 1) is None
    del track[2]
    assert motion(track, 3, "position", 1) is None
