"""Verify installed distribution metadata and imports."""

from importlib.metadata import version
import scientific_cad

assert scientific_cad.__version__ == version("Scientific-CAD")
assert scientific_cad.CAD
