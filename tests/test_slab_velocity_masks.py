import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts/science"))

from compare_compressive_front import Grid
from measure_slab_velocity import control_measures, measurements
from project_slab_velocity_masks import project, UNIT_VELOCITY_CMS


def test_three_dimensional_cut_and_positive_slab_intersection():
    edges = np.array([-50., -30., -29., -10., -9., 0., 9., 11., 30., 50.])
    shape = (2, len(edges) - 1, 9)
    v = {k: np.zeros(shape) for k in ("vx1", "vx2", "vx3")}
    for i in range(shape[1]):
        v["vx1"][0, i, i] = 61e5 / UNIT_VELOCITY_CMS
        v["vx3"][0, i, i] = 81e5 / UNIT_VELOCITY_CMS
    v["vx2"][1, 4, 0] = 99.999e5 / UNIT_VELOCITY_CMS
    v["vx2"][1, 4, 1] = 100.001e5 / UNIT_VELOCITY_CMS
    masks, counts = project(v, edges, shape[0], shape[2], planes=1)
    assert masks["full"][0].all()
    assert masks["slab30"][0].tolist() == [False, True, True, True, True, True, True, True, False]
    assert masks["slab10"][0].tolist() == [False, False, False, True, True, True, True, False, False]
    assert masks["slab10"][1].tolist() == [False, True] + [False]*7
    assert counts == {"full": 10, "slab30": 8, "slab10": 5}


def test_empty_nondetection_undefined_fit_and_distinct_targets():
    grid = Grid(np.array([-.5, 1.]), np.array([-1., 0., 2.]), np.array([-1., 1.]), np.array([-2., 0., 2.]))
    full_path = np.array([[1., 0.], [4., 2.]])
    slab_path = np.array([[0., 0.], [1., 1.]])
    initial = np.ones((2, 2))
    current = np.array([[.8, .99], [.99, .8]])
    use = np.ones_like(initial, dtype=bool)
    selected = SimpleNamespace(mask=np.array([[True, True], [False, False]]), deficit=np.zeros((2, 2)))
    data = measurements(grid, selected, use, full_path, slab_path, current, initial, use)
    assert (data["selected_kpc2"], data["overlap_kpc2"], data["missed_kpc2"], data["false_exterior_kpc2"]) == (6., 2., 6., 4.)
    assert (data["overlap_slab_kpc2"], data["completeness"], data["purity"]) == (0., .25, 1/3)
    assert data["true_area_physically_dimmed_kpc2"] == 6.
    assert control_measures(grid, None, use, use) == ("undefined", None, None)
    assert measurements(grid, None, use, full_path, slab_path, current, initial, use)["selected_kpc2"] is None
    selected.mask[:] = False
    assert control_measures(grid, selected, use, use) == ("empty", 0., False)
    assert measurements(grid, selected, use, full_path, slab_path, current, initial, use)["purity"] is None
