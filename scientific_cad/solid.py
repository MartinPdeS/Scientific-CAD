"""Immutable implicit solid expressions in metres."""

from dataclasses import dataclass
import numpy as np
from . import _native


def _vector(value):
    """Validate a Cartesian SI triple."""
    data = np.asarray(value)
    if data.shape != (3,) or data.dtype.kind not in "iuf" or not np.isfinite(data).all():
        raise ValueError("Provide three finite Cartesian coordinates.")
    return data.astype(float)


@dataclass(frozen=True, slots=True, kw_only=True)
class Solid:
    """A bounded implicit solid. Construct with box, sphere, cylinder, extrude or revolve.

    Bounds and axis-aligned feature planes are in metres. Combinations
    retain conservative bounds. Expressions own their child geometry.
    """

    _expression: _native.Solid
    bounds: tuple
    planes: tuple = ((), (), ())
    rectilinear: bool = False
    curves: tuple = ()

    def sizing_windows(self, *, chord_error):
        """Return axis intervals carrying circular curvature constraints.

        Parameters
        ----------
        chord_error : float
            Positive target sagitta in metres for sphere and cylinder arcs.

        Returns
        -------
        tuple
            Three sequences of (start, end, maximum step) in metres.
            Boolean operands retain conservative windows even for hidden
            surfaces. This controls sampling, not final surface error.
        """
        if not np.isscalar(chord_error) or not np.isfinite(chord_error) or chord_error <= 0:
            raise ValueError("Expected a positive finite chord error.")
        windows = [[], [], []]
        for center, radius, dimensions in self.curves:
            sag = min(chord_error, radius)
            step = min(radius / 2, 2 * np.sqrt(sag * (2 * radius - sag)) / np.sqrt(dimensions))
            for axis in range(dimensions):
                start = max(self.bounds[0][axis], center[axis] - radius)
                end = min(self.bounds[1][axis], center[axis] + radius)
                if start < end:
                    windows[axis].append((start, end, step))
        return tuple(tuple(axis) for axis in windows)


    def field(self, *, points):
        """Evaluate the implicit field, negative inside and positive outside.

        Parameters
        ----------
        points : real array_like, shape (N, 3)
            Coordinates in metres. Noncontiguous inputs may be copied.

        Returns
        -------
        ndarray, shape (N,)
            Owned float64 values in metres. Boolean operations preserve
            signs but need not preserve exact distances.
        """
        data = np.asarray(points)
        if data.dtype.kind not in "iuf" or data.ndim != 2 or data.shape[1] != 3 or not np.isfinite(data).all():
            raise ValueError("Expected finite real (N,3) points.")
        return self._expression.evaluate(np.require(data, dtype=float, requirements=["C", "A"]))

    def translated(self, *, offset):
        """Return a copy moved by a three-component offset in metres."""
        delta = _vector(offset)
        return Solid(_expression=self._expression.translate(delta), bounds=tuple(tuple(row) for row in np.asarray(self.bounds) + delta), planes=tuple(tuple(x + d for x in axis) for axis, d in zip(self.planes, delta)), rectilinear=self.rectilinear, curves=tuple((tuple(np.asarray(center) + delta), radius, dimensions) for center, radius, dimensions in self.curves))

    def _combine(self, other, operation):
        """Compose two fields and retain their axis-aligned feature planes."""
        if not isinstance(other, Solid):
            return NotImplemented
        lower, upper = self.bounds
        if operation == "|":
            lower = tuple(np.minimum(lower, other.bounds[0]))
            upper = tuple(np.maximum(upper, other.bounds[1]))
        elif operation == "&":
            lower = tuple(np.maximum(lower, other.bounds[0]))
            upper = tuple(np.minimum(upper, other.bounds[1]))
            if np.any(np.asarray(lower) >= upper):
                raise ValueError("No volumetric intersection.")
        return Solid(_expression=self._expression.combine(other._expression, operation), bounds=(lower, upper), planes=tuple(tuple(sorted(set(a + b))) for a, b in zip(self.planes, other.planes)), rectilinear=self.rectilinear and other.rectilinear, curves=self.curves + other.curves)

    def __or__(self, other):
        """Return the union."""
        return self._combine(other, "|")

    def __and__(self, other):
        """Return the intersection."""
        return self._combine(other, "&")

    def __sub__(self, other):
        """Subtract the second solid."""
        return self._combine(other, "-")


def box(*, origin, size):
    """Build an axis-aligned Solid from lower corner and positive extents in metres."""
    lower = _vector(origin)
    upper = lower + _vector(size)
    if not np.all(np.isfinite(upper) & (upper > lower)):
        raise ValueError("Expected positive, representable box dimensions.")
    return Solid(_expression=_native.box(lower, upper), bounds=(tuple(lower), tuple(upper)), planes=tuple(zip(lower, upper)), rectilinear=True)


def sphere(*, center, radius):
    """Build a spherical Solid from a Cartesian centre and positive radius in metres."""
    point = _vector(center)
    if not 0 < radius < np.inf:
        raise ValueError("Expected a positive radius.")
    return Solid(_expression=_native.round_solid(point, radius, 0), bounds=(tuple(point - radius), tuple(point + radius)), curves=((tuple(point), radius, 3),))


def cylinder(*, center, radius, height):
    """Build a z-aligned Solid centred at center. All lengths are in metres."""
    point = _vector(center)
    if not 0 < radius < np.inf or not 0 < height < np.inf:
        raise ValueError("Expected a positive radius and height.")
    extent = np.array([radius, radius, height / 2])
    return Solid(_expression=_native.round_solid(point, radius, height / 2), bounds=(tuple(point - extent), tuple(point + extent)), planes=((), (), (point[2] - height / 2, point[2] + height / 2)), curves=((tuple(point), radius, 2),))


def _profile(vertices):
    """Validate an open list of polygon corners in metres."""
    points = np.asarray(vertices, dtype=float)
    if points.ndim != 2 or points.shape[1] != 2 or len(points) < 3 or not np.isfinite(points).all():
        raise ValueError("Expected at least three finite polygon vertices.")
    following = np.roll(points, -1, axis=0)
    if np.any(np.all(points == following, axis=1)) or not np.sum(points[:, 0] * following[:, 1] - points[:, 1] * following[:, 0]):
        raise ValueError("Remove repeated endpoints and zero-area profiles.")
    return points


def extrude(*, vertices, height, z=0.0):
    """Extrude a simple (N,2) XY polygon from z along +z. All lengths are metres."""
    points = _profile(vertices)
    if not 0 < height < np.inf or not np.isfinite(z):
        raise ValueError("Expected finite z and positive height.")
    return Solid(_expression=_native.profile(points, z, height), bounds=((*points.min(axis=0), z), (*points.max(axis=0), z + height)), planes=((), (), (z, z + height)))


def revolve(*, vertices):
    """Revolve a simple (N,2) radius–z polygon in metres fully around z."""
    points = _profile(vertices)
    if np.any(points[:, 0] < 0):
        raise ValueError("Radius cannot be negative.")
    radius = points[:, 0].max()
    return Solid(_expression=_native.profile(points, 0, 0), bounds=((-radius, -radius, points[:, 1].min()), (radius, radius, points[:, 1].max())))
