"""Verify installed distribution metadata and imports."""

from importlib.metadata import version
import scientific_cad

assert scientific_cad.__version__ == version("Scientific-CAD")
assert scientific_cad.CAD
assert scientific_cad.sphere(center=(0, 0, 0), radius=1).field(points=[[0, 0, 0]])[0] == -1
