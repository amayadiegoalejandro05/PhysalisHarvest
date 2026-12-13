import numpy as np
from robot_vision_xyz.geometry import original_pixels, pair_is_valid, select_xyz


def test_projection_mirror_and_independent_xyz():
    depth = np.zeros((4, 6), dtype=np.uint16)
    depth[1, 4] = 2000
    k = (4, 5, 2, 2)
    matrix = np.array([[4, 0, 2, 0], [0, 5, 2, 0], [0, 0, 1, 0]])
    origin = original_pixels(depth, matrix, k, True)
    assert select_xyz(origin, depth, k, 1, 1) == ((1., -.4, 2.), (4, 1))
    assert select_xyz(origin, depth, k, 4, 1) is None
    assert select_xyz(origin, depth, k, -1, 1) is None


def test_pair_window_and_expiration():
    assert pair_is_valid(95, 100, 110, 5, 15)
    assert not pair_is_valid(94, 100, 110, 5, 15)
    assert not pair_is_valid(95, 100, 111, 5, 15)
    assert not pair_is_valid(95, 100, 99, 5, 15)
