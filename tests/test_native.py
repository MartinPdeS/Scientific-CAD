"""Public native CAD checks, independent of OpenCASCADE."""

import numpy as np
import pytest
from scientific_cad import box, cylinder, extrude, revolve, sphere


def test_boolean_fields():
    """Check signs, translation, strided input and ownership."""
    block = box(origin=(-1, -1, -1), size=(2, 2, 2))
    hole = cylinder(center=(0, 0, 0), radius=0.5, height=3)
    sample = np.array([[0, 0, 0], [0.75, 0, 0], [2, 0, 0]], dtype=np.float32)[::-1]
    sample.setflags(write=False)
    result = (block - hole).field(points=sample)
    np.testing.assert_array_equal(np.sign(result), [1, -1, 1])
    np.testing.assert_array_equal(np.sign((block & hole).field(points=sample)), [1, 1, -1])
    pair = block | block.translated(offset=(2, 0, 0))
    assert np.all(pair.field(points=sample) < 0)
    assert result.flags.owndata
    assert sphere(center=(0, 0, 0), radius=2).field(points=[[0, 0, 0], [3, 4, 0]]).tolist() == [-2, 3]
    assert block.field(points=np.empty((0, 3))).shape == (0,)


def test_sketch():
    """Compare a revolved annulus and concave extruded profile with known cuts."""
    ring = revolve(vertices=[(1, 0), (2, 0), (2, 1), (1, 1)])
    np.testing.assert_allclose(ring.field(points=[[0, 0, 0.5], [1.5, 0, 0.5], [0, 2, 0.5]]), [1, -0.5, 0])
    angle = extrude(vertices=[(0, 0), (2, 0), (2, 1), (1, 1), (1, 2), (0, 2)], height=1)
    np.testing.assert_allclose(angle.field(points=[[1.5, 1.5, 0.5], [0.5, 1.5, 0.5], [0.5, 0.5, 2]]), [0.5, -0.5, 1])


def test_invalid_geometry():
    """Reject malformed input before evaluating an expression."""
    with pytest.raises(ValueError):
        box(origin=(0, 0, 0), size=(1, -1, 1))
    with pytest.raises(ValueError):
        revolve(vertices=[(0, 0), (1, 1), (2, 2)])
    ball = sphere(center=(0, 0, 0), radius=1)
    for points in ([[1, 2]], [[1, 2, np.nan]], [[0, 0, 1j]], ["string"]):
        with pytest.raises(ValueError):
            ball.field(points=points)
