"""Correspondencia de píxeles y XYZ en el marco óptico Depth."""

import numpy as np


def pair_is_valid(rgb_ns, depth_ns, now_ns, skew_ns, age_ns):
    return (
        abs(rgb_ns - depth_ns) <= skew_ns
        and 0 <= now_ns - min(rgb_ns, depth_ns) <= age_ns
        and max(rgb_ns, depth_ns) <= now_ns
    )


def original_pixels(depth, matrix, intrinsics, mirror_depth):
    height, width = depth.shape
    rows, cols = np.nonzero(depth > 0)
    fx, fy, cx, cy = intrinsics
    z = depth[rows, cols].astype(float) / 1000
    xyz = np.column_stack(((cols - cx) * z / fx, (rows - cy) * z / fy, z))
    uvw = xyz @ matrix[:, :3].T + matrix[:, 3]
    forward = np.isfinite(uvw).all(axis=1) & (uvw[:, 2] > 1e-6)
    uvw = uvw[forward]
    uv = np.rint(uvw[:, :2] / uvw[:, 2:3])
    inside = ((uv >= (0, 0)) & (uv < (width, height))).all(axis=1)
    uv = uv[inside].astype(int)
    rows, cols, z = rows[forward][inside], cols[forward][inside], z[forward][inside]
    if mirror_depth:
        uv[:, 0] = width - 1 - uv[:, 0]
    # Sort by depth so that projected collisions select the closest measurement.
    keys = uv[:, 1] * width + uv[:, 0]
    order = np.argsort(z, kind='stable')
    _, first = np.unique(keys[order], return_index=True)
    chosen = order[first]
    source = np.full((height, width), -1, dtype=np.int32)
    source.flat[keys[chosen]] = rows[chosen] * width + cols[chosen]
    return source


def select_xyz(source, depth, intrinsics, x, y):
    height, width = source.shape
    if not (0 <= x < width and 0 <= y < height):
        return None
    index = int(source[y, x])
    if index < 0:
        return None
    v, u = divmod(index, depth.shape[1])
    z = float(depth[v, u]) / 1000
    if not np.isfinite(z) or z <= 0:
        return None
    fx, fy, cx, cy = intrinsics
    return ((u - cx) * z / fx, (v - cy) * z / fy, z), (u, v)
