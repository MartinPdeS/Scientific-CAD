"""Verify installed distribution metadata and imports."""

from importlib.metadata import version
import scientific_cad

assert scientific_cad.__version__ == version("Scientific-CAD")
assert scientific_cad.CAD
assert scientific_cad.sphere(center=(0, 0, 0), radius=1).field(points=[[0, 0, 0]])[0] == -1
ring = scientific_cad.revolve(vertices=[(1, 0), (2, 0), (2, 1), (1, 1)])
assert ring.field(points=[[1.5, 0, 0.5]])[0] == -0.5
